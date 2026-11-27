"""DLV-06: check a proposed design and exact ideal-law algebra, never execute it.

Standard library only. No RNG, dataset generation, native imports or dispatch.
Algebraic faithfulness is checked by two separately specified representations:
Gaussian conditional covariance and separation in the ancestral moral graph.
This checks stipulated ideal SEMs, not serialized samples or native behavior.
"""
import argparse
from copy import deepcopy
from fractions import Fraction as Q
from itertools import combinations
import json
import hashlib
from pathlib import Path


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def validate(p, b):
    require(p['status'].startswith('candidate'), 'not a launch grant')
    require(p['authority']['design_only'] and not any(
        v for k, v in p['authority'].items() if k != 'design_only'), 'authority')
    main = [f for f in p['sampling']['families'] if f['role'] == 'main']
    challenge = [f for f in p['sampling']['families'] if f['role'] != 'main']
    require(len(main) == 4 and sum(f['datasets'] for f in main) == 24, 'main frame')
    require(len(challenge) == 2 and sum(f['datasets'] for f in challenge) == 8,
            'protected frame')
    require(p['sampling']['main_role_by_slot'].count('mediated') == 3 and
            p['sampling']['main_role_by_slot'].count('false_reverse') == 1 and
            p['sampling']['main_role_by_slot'].count('sound_direct') == 2, 'roles')
    counts = p['frame_counts']
    expected = {'main_datasets': 24, 'main_assignments': 48,
                'main_suffix_obligations': 48 * 3 + 12 * 2,
                'pilot_datasets': 4, 'pilot_assignments': 8,
                'pilot_suffix_obligations': 8 * 3 + 2 * 2,
                'challenge_datasets': 8, 'challenge_assignments': 16,
                'challenge_suffix_obligations': 16 * 3,
                'total_suffix_obligations': 168 + 28 + 48,
                'qualification_suffix_ceiling': 10}
    require(counts == expected, 'assigned obligations must remain visible')
    c = p['calibration']
    require(len(c['classes']) * c['main_templates_per_class'] * c['contracts'] ==
            c['main_classifications'] == 96, 'calibration denominator')
    require(len(c['classes']) * c['protected_templates_per_class'] * c['contracts'] ==
            c['protected_classifications'] == 32, 'protected denominator')
    require(c['critical_expected_errors_allowed'] == 0, 'critical controls')
    require(p['resource_caps']['core_provider_sends'] == 0, 'offline core')
    require(p['resource_caps']['automatic_retries'] == 0, 'retry authority')
    o, ob = p['optional_paid'], b['optional']
    require(not o['default_enabled'] and not ob['default_enabled'], 'paid opt-in')
    per_world = o['consumers'] * len(o['conditions']) * o['directions_per_target'] * \
        o['max_application_stages_per_direction']
    require((len(o['selected_main']) + len(o['selected_challenge'])) * per_world ==
            o['main_and_challenge_physical_send_ceiling'] == 128, 'optional core sends')
    require(len(o['selected_pilot']) * per_world == o['pilot_physical_send_ceiling'] == 32,
            'optional pilot sends')
    sends = o['total_physical_send_ceiling']
    require(sends == ob['physical_send_ceiling'] == 160, 'physical send cap')
    quote = Q(ob['input_tokens_per_send']) * Q(ob['admissible_input_price_USD_per_million']) + \
        Q(ob['total_completion_tokens_per_send']) * Q(ob['admissible_output_price_USD_per_million'])
    require(quote.denominator == 1 and int(quote) == ob['per_send_reservation_microUSD'],
            'microUSD request quote')
    require(sends * quote == ob['total_request_reservation_microUSD'] ==
            ob['pilot_reservation_microUSD'] + ob['main_and_challenge_reservation_microUSD'],
            'aggregate liability')
    require(ob['total_request_reservation_microUSD'] + ob['unallocated_headroom_microUSD'] ==
            ob['hard_cap_microUSD'] == 25_000_000, 'hard cap')
    full = b['full_mat_matrix_contrast']
    n = sum(2 * len(f['order']) * (len(f['order']) - 1) * f['datasets'] for f in main)
    require(n == full['calls_per_condition'] == 2040 and
            2 * n == full['two_conditions_calls'] == 4080, 'quadratic native chain')
    require(2 * n * quote == full['cost_at_conservative_price_and_token_caps_microUSD'],
            'excluded full matrix cost')
    # PC:136 registered MAT suffixes +36 baseline prefixes +8 qualification entries.
    require(136 + 36 + 8 <= p['resource_caps']['core_pc_fit_entries'], 'core PC cover')
    require(p['resource_caps']['core_pc_fit_entries'] +
            p['resource_caps']['optional_pc_fit_entries'] ==
            p['resource_caps']['total_pc_fit_entries'], 'aggregate PC cap')
    return {'assigned_suffix_obligations': counts['total_suffix_obligations'],
            'optional_physical_send_ceiling': sends,
            'optional_request_liability_USD': str(Q(sends * quote, 1_000_000)),
            'optional_hard_cap_USD': '25', 'field_accuracy_certified': False}


def subsets(items):
    for n in range(len(items) + 1):
        yield from combinations(items, n)


def solve(a, v):
    m = [list(row) + [value] for row, value in zip(a, v)]
    for i in range(len(m)):
        pivot = next(j for j in range(i, len(m)) if m[j][i])
        m[i], m[pivot] = m[pivot], m[i]
        scale = m[i][i]
        m[i] = [x / scale for x in m[i]]
        for j in range(len(m)):
            if j != i:
                value = m[j][i]
                m[j] = [x - value * y for x, y in zip(m[j], m[i])]
    return [row[-1] for row in m]


def separated(x, y, s, parents):
    # Restrict to ancestors of {x,y} union S, marry parents, remove S, test reachability.
    ancestors = {x, y, *s}
    frontier = list(ancestors)
    while frontier:
        for parent in parents[frontier.pop()]:
            if parent not in ancestors:
                ancestors.add(parent)
                frontier.append(parent)
    graph = {v: set() for v in ancestors}
    for v in ancestors:
        ps = parents[v] & ancestors
        for u in ps:
            graph[u].add(v)
            graph[v].add(u)
        for u, w in combinations(ps, 2):
            graph[u].add(w)
            graph[w].add(u)
    visited, frontier = set(s), [x]
    while frontier:
        v = frontier.pop()
        if v == y:
            return False
        if v not in visited:
            visited.add(v)
            frontier.extend(graph[v] - visited)
    return True


def algebra(f):
    order, edges = f['order'], f['edges']
    require(len(order) == len(set(order)), 'node identity')
    index = {v: i for i, v in enumerate(order)}
    n = len(order)
    parents = {v: set() for v in order}
    loadings = [[Q(int(i == j)) for j in range(n)] for i in range(n)]
    for v in order:
        i = index[v]
        for e in (e for e in edges if e['to'] == v):
            j, coefficient = index[e['from']], Q(e['coefficient'])
            require(j < i and coefficient, 'nonzero topological coefficient')
            parents[v].add(e['from'])
            loadings[i] = [a + coefficient * b for a, b in zip(loadings[i], loadings[j])]
    var = {r['node']: Q(r['variance']) for r in f['noise_variances']}
    require(set(var) == set(order) and all(x > 0 for x in var.values()), 'noise variances')
    sigma = [[sum(loadings[i][k] * loadings[j][k] * var[order[k]] for k in range(n))
              for j in range(n)] for i in range(n)]
    checks, failures = 0, []
    for x, y in combinations(order, 2):
        i, j = index[x], index[y]
        for s in subsets([v for v in order if v not in (x, y)]):
            si = [index[v] for v in s]
            partial = sigma[i][j]
            if si:
                beta = solve([[sigma[a][b] for b in si] for a in si],
                             [sigma[a][j] for a in si])
                partial -= sum(sigma[i][a] * b for a, b in zip(si, beta))
            sep = separated(x, y, s, parents)
            checks += 1
            if sep != (partial == 0):
                failures.append({'x': x, 'y': y, 'condition': list(s),
                                 'd_separated': sep, 'conditional_covariance': str(partial)})
    total = loadings[index['Y']][index['X']]
    require(total == Q(f['total_mean_contrast']), 'natural response derivation')
    require(not parents['X'], 'root intervention response witness')
    response_var = sigma[index['Y']][index['Y']] - total * total * var['X']
    require(response_var > 0, 'positive residual response variance')
    require('X' in parents['A'] and 'X' not in parents['Y'] and 'A' not in parents['X'],
            'target structural truths')
    return {'family': f['id'], 'nodes': n, 'conditional_independences_checked': checks,
            'failures': failures, 'ideal_gaussian_faithful': not failures,
            'natural_X_to_Y_mean_contrast': str(total),
            'natural_doX_Y_variance': str(response_var),
            'same_queried_marginal_direct_countermodel': {
                'Y': str(total) + '*X + independent Gaussian noise',
                'noise_variance': str(response_var),
                'scope': 'same do(X) marginal of Y only, not the full observed joint law'},
            'full_clamp_X_to_A_mean_contrast': next(e['coefficient'] for e in edges
                                                   if e['from'] == 'X' and e['to'] == 'A')}


def self_test(p, b):
    for mutate in ('authority', 'assigned', 'rate', 'send', 'retry'):
        pp, bb = deepcopy(p), deepcopy(b)
        if mutate == 'authority': pp['authority']['spending'] = True
        if mutate == 'assigned': pp['frame_counts']['main_suffix_obligations'] -= 1
        if mutate == 'rate': bb['optional']['admissible_output_price_USD_per_million'] = '11'
        if mutate == 'send': pp['optional_paid']['total_physical_send_ceiling'] += 1
        if mutate == 'retry': pp['resource_caps']['automatic_retries'] = 1
        try:
            validate(pp, bb)
        except ValueError:
            continue
        raise ValueError('mutation accepted: ' + mutate)
    # Collider: conditioning opens its path; chain: conditioning blocks its path.
    require(separated('X', 'Z', (), {'X': set(), 'Z': set(), 'A': {'X', 'Z'}}), 'collider')
    require(not separated('X', 'Z', ('A',), {'X': set(), 'Z': set(), 'A': {'X', 'Z'}}),
            'conditioned collider')
    require(separated('X', 'Y', ('A',), {'X': set(), 'A': {'X'}, 'Y': {'A'}}), 'chain')
    require(solve([[Q(2), Q(1)], [Q(1), Q(2)]], [Q(1), Q(0)]) == [Q(2, 3), Q(-1, 3)],
            'rational solve')
    return {'rejected_design_mutations': 5, 'analytic_controls': 4}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--algebra', action='store_true')
    parser.add_argument('--family', help='Restrict algebra to one changed source recipe')
    args = parser.parse_args()
    here = Path(__file__).resolve().parent
    p = json.loads((here / 'protocol.json').read_text(encoding='utf-8'))
    b = json.loads((here / 'budget.json').read_text(encoding='utf-8'))
    result = {'schema': 'q1.second_study.design_check/v1', 'tickets': p['tickets'],
              'scope': 'design arithmetic and optional exact ideal-law algebra only',
              'design': validate(p, b), 'checker_controls': self_test(p, b),
              'datasets_drawn': 0, 'native_fits': 0, 'provider_sends': 0,
              'execution_authority': False}
    result['input_sha256'] = {name: hashlib.sha256((here / name).read_bytes()).hexdigest()
                              for name in ('protocol.json', 'budget.json', 'check_design.py')}
    if args.algebra:
        selected = [f for f in p['sampling']['families']
                    if args.family is None or f['id'] == args.family]
        require(bool(selected), 'unknown family')
        result['algebra'] = [algebra(f) for f in selected]
    print(json.dumps(result, indent=2))
    if any(r['failures'] for r in result.get('algebra', [])):
        raise SystemExit(2)


if __name__ == '__main__':
    main()
