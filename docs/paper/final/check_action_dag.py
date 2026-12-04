"""DLV-06/11: structural Q1 work-order checks; never certifies scientific evidence."""
import argparse
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def active(node, mode, diagnostic_subset=False):
    condition = node['when']
    return {'always': True,
            'new_native_work': mode in ('prospective_audit', 'targeted_diagnostic'),
            'prospective_audit': mode == 'prospective_audit',
            'targeted_diagnostic_or_prespecified_subset': mode == 'targeted_diagnostic' or
                (mode == 'prospective_audit' and diagnostic_subset),
            'scientific_repair': mode == 'scientific_repair',
            'nonrepair_return': mode != 'scientific_repair'}[condition]


def plan(data, mode, completed=(), diagnostic_subset=False):
    if mode not in data['decision_values']:
        raise ValueError('unknown decision')
    nodes = {n['id']: n for n in data['nodes']}
    if len(nodes) != len(data['nodes']):
        raise ValueError('duplicate node')
    completed = set(completed)
    if completed - set(nodes):
        raise ValueError('unknown completion')
    selected = {k: n for k, n in nodes.items() if active(n, mode, diagnostic_subset)}
    dependencies = {}
    for key, node in nodes.items():
        deps = set(node['depends_on'])
        if deps - set(nodes):
            raise ValueError('unknown dependency')
        if not node.get('must_show') or not node.get('owner'):
            raise ValueError('unowned or untestable node')
        if key in selected:
            deps.update(node.get('conditional_required', {}).get(mode, []))
            if diagnostic_subset and mode == 'prospective_audit':
                deps.update(node.get('conditional_optional_required', {}).get('diagnostic_subset_selected', []))
            if deps - set(selected):
                raise ValueError('active node needs inactive dependency')
            dependencies[key] = deps
    order = []
    remaining = dict(dependencies)
    while remaining:
        layer = sorted(k for k, deps in remaining.items() if deps <= set(order))
        if not layer:
            raise ValueError('dependency cycle')
        order.extend(layer)
        for key in layer:
            del remaining[key]
    if completed - set(selected):
        raise ValueError('inactive completion cannot be credited')
    for key in completed:
        if not dependencies[key] <= completed:
            raise ValueError('completion lacks prerequisite: ' + key)
    ready = [k for k in order if k not in completed and dependencies[k] <= completed]
    return {'mode': mode, 'order': order, 'ready': ready,
            'blocked': {k: sorted(v - completed) for k, v in dependencies.items()
                        if k not in completed and v - completed},
            'release_completed': 'RELEASE' in completed,
            'scope': 'Dependency structure only; prepared/scoped receipts do not adopt scientific gates.'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--decision', choices=['existing_evidence', 'prospective_audit',
                                             'targeted_diagnostic', 'scientific_repair'], default='existing_evidence')
    parser.add_argument('--completed', default='', help='Explicit comma-separated adjudicated completions')
    parser.add_argument('--diagnostic-subset', action='store_true')
    args = parser.parse_args()
    data = json.loads((HERE / 'Q1_ACTION_DAG.json').read_text(encoding='utf8'))
    print(json.dumps(plan(data, args.decision, filter(None, args.completed.split(',')),
                          args.diagnostic_subset), indent=2))
