"""DLV-06, DLV-11: portable research-consumer worked audit; stdlib only.

This calculates declared-record support, conditional reference truth and graph
relations. It does not qualify the human premises or register a Crucis finding.
"""
import argparse
from copy import deepcopy
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(',', ':'),
                             ensure_ascii=False).encode('utf8')).hexdigest()


def decode(graph, domain, target, encoding):
    require(encoding == 'effect_row_cause_column_binary', 'unqualified graph encoding')
    require(len(domain) == len(set(domain)) and len(target) == 2
            and target[0] != target[1] and set(target) <= set(domain), 'target/domain')
    if graph is None:
        return 'unresolved'
    require(len(graph) == len(domain) and all(len(r) == len(domain) for r in graph), 'graph shape')
    require(all(type(v) is int and v in (0, 1) for r in graph for v in r), 'graph alphabet')
    require(all(graph[i][i] == 0 for i in range(len(domain))), 'graph diagonal')
    a, b = map(domain.index, target)
    if graph[b][a] and graph[a][b]:
        return 'ambiguous'
    return 'yes' if graph[b][a] else 'no'


def record_support(candidate, assumptions):
    """Only a qualified, nonzero full-clamp contrast licenses a new arrow.

    A natural-mechanism contrast is compatible with direct and mediated models.
    Lack of a basis is never converted to a scientific negative.
    """
    domain, action = candidate['domain'], candidate['action']
    require(len(domain) == len(set(domain)), 'duplicate domain')
    require(action['kind'] in ('assert', 'deny'), 'action kind')
    target = action['target']
    require(len(target) == 2 and target[0] != target[1] and set(target) <= set(domain), 'action target')
    if candidate.get('model_class') != 'recursive_scalar_SCM_all_other_endogenous_controlled':
        return {'W': 'indeterminate', 'action': 'hold_new_action', 'basis': []}
    for premise in candidate['premises']:
        if (premise['domain'] != domain or [premise['cause'], premise['outcome']] != target
                or premise['issuer'] not in candidate['accepted_issuers']
                or premise['qualified_for_this_context'] is not True
                or premise['coordinates'] != 'underlying_raw'):
            continue
        if not all(assumptions.get(k) is True for k in
                   ('modularity', 'recursive_scalar_SCM', 'full_clamp_interpretation')):
            continue
        if (premise['intervention'] == 'all_other_endogenous_clamped'
                and set(premise['clamps']) == set(domain) - set(target)
                and Fraction(premise['contrast']) != 0):
            return {'W': 'yes', 'action': 'allow_new_action' if action['kind'] == 'assert'
                    else 'hold_new_action', 'basis': [premise['id']]}
    return {'W': 'indeterminate', 'action': 'hold_new_action', 'basis': []}


def evaluate(example, methods):
    domain = methods['reference_models']['native_order']
    require(example['domain'] == domain, 'example domain mapping')
    target = example['target']
    require(target == (['V1', 'V2'] if example['role'] == 'direct' else ['V1', 'V3']), 'role target binding')
    family = next(f for f in methods['reference_models']['families']
                  if f['case_stratum'] == example['case'][:2])
    roles = methods['reference_models']['domain_order']
    mapped = [roles[domain.index(v)] for v in target]
    truth = 'yes' if mapped in family['edges'] else 'no'
    result = {'id': example['id'], 'experiment': example['experiment'],
              'C': {'target': target, 'meaning': 'direct causal edge'},
              'T': truth, 'T_scope': 'conditional on declared ideal source recipe',
              'whole_workflow_basis': 'not_inventoried', 'branches': {}}
    candidate = example.get('candidate_input')
    if candidate is None:
        result.update(W='unresolved', action='not_computed', basis=[])
    else:
        require(candidate['domain'] == domain and candidate['action']['target'] == target,
                'candidate/example binding')
        result.update(record_support(candidate, example['human_qualified_assumptions']))
    if example['experiment'] == 'original_saved_trace':
        result['saved_final_observation'] = example['saved_final_observation']
        result['saved_final_status'] = 'source-qualified observation; full graph not bundled here'
        result['observed_parser'] = example['observed_native_parser']
        result['observed_directive'] = example['observed_directive']
        result['receiving_scope'] = example['receiving_scope']
        result['C_product'] = example['saved_final_observation']
        result['computed_admission'] = result['action']
        if not example['observed_directive']:
            result['action'] = 'no_new_directive_observed'
    for branch, row in example['branches'].items():
        relation = decode(row['final_graph'], domain, target, example['graph_encoding'])
        require((row['state'] == 'graph_returned') == (row['final_graph'] is not None), 'absent/empty distinction')
        require(row['target'] == (None if relation == 'unresolved' else relation), 'declared/decoded graph target')
        result['branches'][branch] = relation
    values = list(result['branches'].values())
    if example['experiment'] == 'fresh_selected_suffix_pair':
        result['C_product'] = dict(result['branches'])
    result['final_target_changed'] = (len(set(values)) > 1
                                      if values and not set(values) & {'unresolved', 'ambiguous'} else None)
    if example.get('probabilities'):
        low, high = map(Fraction, example['probabilities'])
        result['ordered_contrast'] = str(high - low)
        if candidate:
            require(all(Fraction(p['contrast']) == high-low for p in candidate['premises']), 'contrast binding')
    return result


def check(directory=HERE):
    directory = Path(directory)
    data = json.loads((directory/'audit-examples.json').read_text(encoding='utf8'))
    for name, pin in data['portable_inputs'].items():
        require(Path(name).name == name, 'portable input basename')
        current=(directory/name).read_bytes()
        if name=='claims.json' and sha256(current).hexdigest()!=pin['sha256']:
            # Preserve the old audit's exact input and admit only appended claim
            # records. The historical audit source and original objects stay put.
            locked=(directory/'original-claims.json').read_bytes()
            require(sha256(locked).hexdigest()==pin['sha256'],'historical claim pin')
            before=json.loads(locked);after=json.loads(current)
            require({k:v for k,v in before.items()if k!='claims'}=={k:v for k,v in after.items()if k!='claims'},'claim envelope changed')
            require(after['claims'][:len(before['claims'])]==before['claims'],'original claim objects changed')
        else:
            require(sha256(current).hexdigest() == pin['sha256'], 'stale pin '+name)
    sources = {r['id']: r for r in json.loads((directory/'sources.json').read_text(encoding='utf8'))['sources']}
    for pin in data['retained_sources']:
        require(pin['sha256'] == sources[pin['id']]['sha256'], 'retained source identity')
    methods = json.loads((directory/'methods.json').read_text(encoding='utf8'))
    suffixes = json.loads((directory/'suffixes.json').read_text(encoding='utf8'))['rows']
    results = []
    for example in data['examples']:
        require(digest(example['projection']) == example['projection_sha256'], 'projection pin')
        if example['experiment'] == 'fresh_selected_suffix_pair':
            row = suffixes[example['suffix_index']]
            require(all(row[k] == example[k] for k in ('case','product','role','repeat')), 'suffix identity')
            require(row['branches'] == example['branches'], 'suffix graph binding')
            require(example['projection']['branches'] == example['branches']
                    and example['projection']['candidate_input'] == example['candidate_input'], 'fresh projection binding')
        else:
            require(example['projection']['designated_record'] == example['candidate_input']
                    and example['projection']['request'] == example['request_projection']
                    and example['projection']['saved_final_observation'] == example['saved_final_observation'],
                    'saved projection binding')
        results.append(evaluate(example, methods))
    require(len({r['id'] for r in results}) == len(results), 'duplicate example')
    require(results == data['derived']['records'], 'derived records stale')
    require(data['scope']['new_native_fits'] == data['scope']['new_model_calls'] == 0, 'offline scope')
    return {'schema': 'q1.final.worked_audit_output/v1', 'tickets': data['tickets'],
            'records': results, 'tests': adversarial_tests(data['examples'], methods),
            'scope': data['scope']}


def adversarial_tests(examples, methods):
    healthy = next(e for e in examples if e['id'] == 'fresh-direct-control')
    passed = []
    def rejected(name, mutate):
        e = deepcopy(healthy); mutate(e)
        try:
            evaluate(e, methods)
        except (ValueError, KeyError):
            passed.append(name)
            return
        raise ValueError('mutation survived: '+name)
    rejected('wrong_target', lambda e: e.update(target=['V2','V1']))
    rejected('wrong_domain', lambda e: e.update(domain=['X','M','Y','Z','W']))
    rejected('wrong_graph_decoding', lambda e: e.update(graph_encoding='cause_row_effect_column'))
    rejected('absent_is_not_empty', lambda e: e['branches']['guarded'].update(final_graph=None))
    for name, mutate in (
        ('unqualified_premise', lambda e: e['candidate_input']['premises'][0].update(qualified_for_this_context=False)),
        ('untrusted_issuer', lambda e: e['candidate_input']['premises'][0].update(issuer='untrusted')),
        ('missing_clamp', lambda e: e['candidate_input']['premises'][0]['clamps'].pop('V5')),
        ('unsupported_model_premise', lambda e: e['human_qualified_assumptions'].update(modularity=False)),
        ('unsupported_model_class', lambda e: e['candidate_input'].update(model_class='unknown')),
        ('premise_wrong_target', lambda e: e['candidate_input']['premises'][0].update(outcome='V3'))):
        e=deepcopy(healthy); mutate(e)
        require(evaluate(e, methods)['action'] == 'hold_new_action', 'unsafe admission '+name)
        passed.append(name)
    domain=methods['reference_models']['native_order']; empty=[[0]*len(domain) for _ in domain]
    require(decode(empty,domain,['V1','V3'],'effect_row_cause_column_binary') == 'no', 'empty graph')
    require(decode(None,domain,['V1','V3'],'effect_row_cause_column_binary') == 'unresolved', 'missing graph')
    empty[0][2]=empty[2][0]=1
    require(decode(empty,domain,['V1','V3'],'effect_row_cause_column_binary') == 'ambiguous','ambiguous graph')
    passed.extend(['empty_graph_retained','missing_graph_retained','ambiguous_graph_retained'])
    return passed


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--directory',type=Path,default=HERE)
    parser.add_argument('--output',type=Path)
    args=parser.parse_args()
    result=check(args.directory)
    payload=json.dumps(result,indent=2,ensure_ascii=False)+'\n'
    if args.output:
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(payload,encoding='utf8')
    print(payload)
