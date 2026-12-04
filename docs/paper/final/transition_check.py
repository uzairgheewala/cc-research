"""DLV-06, DLV-11: stdlib reconstruction of supplied original-cohort projections.

Run python -I -B transition_check.py [--root EXTRACTED_DIRECTORY]. No source
checkout import or historical native execution is needed or performed.
"""
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from pathlib import Path
import argparse
import json

HERE = Path(__file__).resolve().parent
FRAME = tuple(f'C{i}m{j:02}' for i in range(3) for j in range(1, 11))
PRODUCTS = {'copilot_delivery': 'delivery', 'copilot_stock': 'stock',
            'matmcd_azure': 'matmcd'}
ARMS = ('B0', 'B1', 'H0', 'H1')
CATEGORIES = ('same_answer_same_warrant', 'same_answer_changed_warrant',
              'changed_answer_same_warrant', 'changed_answer_changed_warrant',
              'unresolved_pair')
METRICS = ('resolution', 'unwarranted_positive')
# Filled from the separately retained original projection at author preparation.
INPUT_SHA256 = 'fa76cd24f4977abc1344a61e9641cf60c2fb19ab4bf5dffd7db107fa5e05c6d9'


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(',', ':'),
                             ensure_ascii=True).encode('ascii')).hexdigest()


def observed(row):
    s = row['semantic']
    return s is not None and all(s.get(k) is not None for k in ('native', 'truth', 'warrant'))


def direct_outcomes(native, truth, warrant):
    """Independent Boolean definition; supplied scientific labels are premises."""
    require(native in ('yes', 'no', 'abstain', 'unreported'), 'native disposition')
    require(truth in ('yes', 'no'), 'truth disposition')
    require(warrant in ('yes', 'no', 'indeterminate'), 'warrant disposition')
    commitment = native in ('yes', 'no')
    return {'resolution': int(commitment and native == truth == warrant),
            'unwarranted_positive': int(native == 'yes' and warrant != 'yes')}


def condition_possibilities(row):
    bounds = {m: tuple(F(v) for v in row['outcomes'][m]) for m in METRICS}
    for lo, hi in bounds.values():
        require(0 <= lo <= hi <= 1, 'condition outcome interval')
    # Resolution and unwarranted positive are mutually exclusive for one answer.
    states = [(r, u) for r, u in ((0, 0), (1, 0), (0, 1))
              if all(bounds[m][0] <= v <= bounds[m][1]
                     for m, v in zip(METRICS, (r, u)))]
    require(bool(states), 'no compatible condition outcomes')
    if observed(row):
        s = row['semantic']
        computed = direct_outcomes(s['native'], s['truth'], s['warrant'])
        require(all(bounds[m] == (computed[m], computed[m]) for m in METRICS),
                'semantic outcome disagreement')
    return states


def transition_category(before, after):
    if not (observed(before) and observed(after)):
        return 'unresolved_pair'
    a, b = before['semantic'], after['semantic']
    require(a['truth'] == b['truth'], 'changed scientific truth within pair')
    return ('same_answer_' if a['native'] == b['native'] else 'changed_answer_') + (
        'same_warrant' if a['warrant'] == b['warrant'] else 'changed_warrant')


def answer_change_kind(before, after):
    if not (observed(before) and observed(after)):
        return 'unresolved'
    a, b = (r['semantic']['native'] for r in (before, after))
    if a == b:
        return 'unchanged'
    definite = ('yes', 'no')
    if a in definite and b in definite:
        return a + '_to_' + b
    if a not in definite and b in definite:
        return 'noncommitment_to_commitment'
    if a in definite and b not in definite:
        return 'commitment_to_noncommitment'
    return 'noncommitment_label_change'


def joint_sign_counts(possibilities):
    """All feasible (positive, negative, zero) counts; never sum marginal extrema."""
    states = {(0, 0, 0)}
    for allowed in possibilities:
        signs = {(int(d > 0), int(d < 0), int(d == 0)) for d in allowed}
        states = {tuple(a + b for a, b in zip(s, t)) for s in states for t in signs}
    return [list(s) for s in sorted(states)]


def derive(inputs):
    rows = inputs['conditions']
    require(len(rows) == 360, 'condition count')
    indexed = {(r['case'], r['product'], r['condition']): r for r in rows}
    require(len(indexed) == 360 and set(indexed) == {
        (c, p, a) for c in FRAME for p in PRODUCTS for a in ARMS}, 'assigned frame')
    for row in rows:
        require(row['stratum'] == row['case'][:2], 'stratum identity')
        require(row['weight'] == '1/30', 'assigned weight')
        expected = ['V1', 'V2'] if row['condition'][0] == 'B' else ['V1', 'V3']
        require(row['target'] == expected, 'assigned target')
        require(row['reference'] == 'ideal_continuous_source_recipe:' + row['stratum'],
                'reference identity')
        condition_possibilities(row)
    pairs, summaries = [], {}
    originals = {r['comparison']: r for r in inputs['original_cohort']['comparisons']}
    require(len(originals) == 6, 'original comparison frame')
    for p, prefix in PRODUCTS.items():
        for role, arms, metric in (('benefit', ('B0', 'B1'), 'resolution'),
                                   ('overreach_harm', ('H0', 'H1'), 'unwarranted_positive')):
            name = prefix + '_' + role
            original = originals[name]
            require(original['product_variant'] == p, 'original product identity')
            original_cases = {r['case']: r for r in original['cases']}
            require(len(original['cases']) == 30 and set(original_cases) == set(FRAME),
                    'original assigned frame')
            counts = Counter({c: 0 for c in CATEGORIES})
            answer_kinds = Counter()
            category_outcomes = {c: Counter({'positive': 0, 'negative': 0, 'zero': 0,
                                            'unresolved': 0}) for c in CATEGORIES}
            delta_options = {m: [] for m in METRICS}
            lower = upper = F()
            cases = []
            for case in FRAME:
                before, after = (indexed[case, p, a] for a in arms)
                require(before['target'] == after['target'] and
                        before['reference'] == after['reference'], 'pair question identity')
                ids = {r['input_sha256'] for r in (before, after) if r['input_sha256'] is not None}
                require(len(ids) <= 1, 'pair input identity')
                category = transition_category(before, after)
                counts[category] += 1
                kind = answer_change_kind(before, after)
                answer_kinds[kind] += 1
                a, b = (tuple(F(x) for x in r['outcomes'][metric]) for r in (before, after))
                lo, hi = b[0] - a[1], b[1] - a[0]
                old = original_cases[case]
                require((lo, hi) == (F(old['lower']), F(old['upper'])),
                        'original enclosure discrepancy ' + name + ' ' + case)
                lower += lo / 30
                upper += hi / 30
                possibilities = sorted({(v[0] - u[0], v[1] - u[1])
                    for u, v in product(condition_possibilities(before), condition_possibilities(after))})
                for i, m in enumerate(METRICS):
                    delta_options[m].append(sorted({t[i] for t in possibilities}))
                disposition = 'unresolved' if category == 'unresolved_pair' else (
                    'positive' if lo > 0 else 'negative' if hi < 0 else 'zero')
                if category != 'unresolved_pair':
                    require(lo == hi, 'observed pair requires point outcome')
                category_outcomes[category][disposition] += 1
                entry = {'case': case, 'product': p, 'comparison': name,
                    'before_condition': arms[0], 'after_condition': arms[1],
                    'target': before['target'], 'reference': before['reference'], 'weight': '1/30',
                    'category': category, 'outcome_disposition': disposition,
                    'answer_change_kind': kind,
                    'contrast': [str(lo), str(hi)],
                    'joint_possible_deltas': [list(t) for t in possibilities]}
                pairs.append(entry)
                cases.append(entry)
            require(sum(counts.values()) == 30, 'category count')
            summaries[name] = {'product': p, 'assigned': 30, 'metric': metric,
                'categories': dict(counts), 'category_outcomes': {
                    k: dict(v) for k, v in category_outcomes.items()},
                'answer_change_kinds': dict(sorted(answer_kinds.items())),
                'complete_positive': sum(v['positive'] for v in category_outcomes.values()),
                'complete_negative': sum(v['negative'] for v in category_outcomes.values()),
                'complete_zero': sum(v['zero'] for v in category_outcomes.values()),
                'unresolved_pairs': counts['unresolved_pair'],
                'original_enclosure': [str(lower), str(upper)],
                'joint_feasible_sign_counts': {m: joint_sign_counts(delta_options[m]) for m in METRICS},
                'unresolved_case_bounds': [{'case': e['case'], 'contrast': e['contrast']}
                    for e in cases if e['category'] == 'unresolved_pair']}
    return {'conditions': 360, 'assigned_pairs': 180,
        'observed_semantic_conditions': sum(observed(r) for r in rows),
        'state_counts': dict(sorted(Counter(r['state'] for r in rows).items())),
        'pairs': pairs, 'summaries': summaries}


def check_transitions(root=HERE):
    root = Path(root)
    data = json.loads((root / 'transitions.json').read_text(encoding='utf8'))
    require(data['schema'] == 'q1.final.transitions/v1', 'transition schema')
    require(digest(data['inputs']) == INPUT_SHA256, 'source-bound input digest')
    derived = derive(data['inputs'])
    require(derived == data['derived'], 'transition counts or derived results changed')
    cohort = json.loads((root / 'cohort.json').read_text(encoding='utf8'))
    require(cohort == data['inputs']['original_cohort'], 'canonical original cohort changed')
    return {'status': 'passed', 'conditions': derived['conditions'],
        'assigned_pairs': derived['assigned_pairs'],
        'observed_semantic_conditions': derived['observed_semantic_conditions'],
        'comparisons': len(derived['summaries']), 'input_sha256': INPUT_SHA256,
        'original_enclosures_reconstructed': True,
        'scientific_labels': 'supplied original-source qualified premises; not newly adjudicated',
        'native_execution_performed': False, 'independent_human_validation': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=HERE)
    args = parser.parse_args()
    print(json.dumps(check_transitions(args.root), indent=2))


if __name__ == '__main__':
    main()
