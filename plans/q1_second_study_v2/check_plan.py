"""DLV-06: exact planning/reference checks, with no native imports or generation."""
from copy import deepcopy
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path


def require(test, reason):
    if not test:
        raise ValueError(reason)


def quantity(value, rho):
    # Small closed expression vocabulary; never evaluate input as Python.
    terms = {'rho': rho, 'rho^2': rho * rho,
             '1-rho^2': 1 - rho * rho, '2*rho': 2 * rho}
    if isinstance(value, bool):
        raise ValueError('boolean scientific quantity')
    return terms[value] if isinstance(value, str) and value in terms else F(value)


def covariance(nodes, edges, rho):
    parents = {v: [u for u, w in edges if w == v] for v in nodes}
    load, noise = {}, {}
    remaining = set(nodes)
    while remaining:
        ready = sorted(v for v in remaining if all(u in load for u in parents[v]))
        require(bool(ready), 'acyclic source class')
        for v in ready:
            require(len(parents[v]) <= 1, 'this finite tree reference')
            noise[v] = 1 - rho * rho if parents[v] else F(1)
            load[v] = {u: F(int(u == v)) for u in nodes}
            for parent in parents[v]:
                for u in nodes:
                    load[v][u] += rho * load[parent][u]
            remaining.remove(v)
    sigma = [[sum(load[v][u] * load[w][u] * noise[u] for u in nodes)
              for w in nodes] for v in nodes]
    return sigma, noise


def reference_checks(p):
    records = []
    ref = p['reference']
    for phase in ('main', 'protected'):
        spec = ref[phase]
        rhos = spec.get('rhos', [spec.get('rho')])
        for value in rhos:
            rho = F(value)
            require(0 < rho < 1, 'positive nondegenerate correlation')
            n = len(spec['nodes'])
            declared = spec['covariance']
            require(isinstance(declared, list) and len(declared) == n and
                    all(isinstance(row, list) and len(row) == n for row in declared),
                    'serialized covariance shape')
            expected = [[quantity(v, rho) for v in row] for row in declared]
            require(all(expected[i][i] == 1 for i in range(n)) and
                    expected[0][1] == expected[1][0] == rho, 'reference covariance')
            if phase == 'protected':
                require(expected[1][2] == expected[2][1] == rho and
                        expected[0][2] == expected[2][0] == rho * rho,
                        'serialized chain covariance')
                require(expected[0][2] - expected[0][1] * expected[1][2] == 0,
                        'chain separating covariance')
                require(expected[0][1] - expected[0][2] * expected[2][1] ==
                        rho * (1 - rho * rho) > 0, 'nonzero chain partial covariance')
            accepted = {'U': [], 'Iplus': [], 'Iminus': []}
            for regime, treatment, response, target in (
                ('Iplus', 'A', 'B', 'yes'), ('Iminus', 'B', 'A', 'no')):
                r = ref['regimes'][regime]
                require(r['treatment'] == treatment and r['response'] == response and
                        type(r['clamp_other_nodes']) is int and r['clamp_other_nodes'] == 0 and
                        r['target_AB'] == target,
                        'serialized control proposition/clamp')
                levels = [quantity(v, rho) for v in r['levels']]
                require(levels == [F(-1), F(1)], 'serialized intervention levels')
                slope, variance, contrast = (quantity(r[k], rho) for k in
                                             ('slope', 'response_variance', 'mean_contrast'))
                require(slope == rho and variance == 1 - rho * rho and
                        contrast == slope * (levels[1] - levels[0]) == 2 * rho,
                        'serialized intervention response law')
            for name, edges in spec['edges_by_model'].items():
                sigma, noise = covariance(spec['nodes'], edges, rho)
                require(sigma == expected, 'full observational law differs: ' + name)
                accepted['U'].append(name)
                for regime in ('Iplus', 'Iminus'):
                    r = ref['regimes'][regime]
                    slope = rho if [r['treatment'], r['response']] in edges else F(0)
                    if slope == quantity(r['slope'], rho) and \
                            noise[r['response']] == quantity(r['response_variance'], rho):
                        accepted[regime].append(name)
            for regime, models in accepted.items():
                require(sorted(models) == sorted(ref['regimes'][regime]['allowed_' + phase]),
                        'incorrect full-clamp reference set')
            records.append({'phase': phase, 'rho': value, 'nodes': n,
                            'covariance_models_checked': len(spec['edges_by_model']),
                            'admissible_models': accepted,
                            'qualified_mean_contrast': str(2 * rho),
                            'full_observational_equivalence': True})
    return records


def validate(p, b):
    require(p['authority']['design_only'] and not any(v for k, v in p['authority'].items()
                                                     if k != 'design_only'), 'authority')
    require(p['reference']['no_selected_true_DAG_in_U'] and
            not p['scoring']['SHD_to_hidden_graph'], 'no hidden point-truth score')
    require(not p['scoring']['better_calibrated_model_effect_confirmatory'], 'no untested repair claim')
    totals = dict(tables=0, table_regime_blocks=0, fresh_prefixes=0,
                  suffix_obligations=0, prefix_provider_send_ceiling=0,
                  core_pc_entries_planned=0, core_kci_invocations_planned=0,
                  mosacd_skeleton_entries_planned=0)
    lanes = {r['id']: r for r in p['lanes']}
    votes, mvotes, boot = (lanes['copilot_judge']['votes'],
                          lanes['mosacd']['votes_per_order'],
                          lanes['copilot_judge']['bootstrap_resamples'])
    require(all(type(x) is int and x > 0 for x in (votes, mvotes, boot)), 'native profile quantities')
    for s in p['phases']:
        d, blocks = s['nodes'], s['table_regime_blocks']
        if s['id'] == 'pilot':
            require(len(s['regimes_by_table']) == len(s['rho_by_table']) == s['tables'] == blocks,
                    'pilot assignments')
        else:
            require(blocks == s['tables'] * len(s['regimes_each']), 'regime assignment frame')
        require(d == len(p['reference']['protected' if s['id'] == 'protected' else 'main']['nodes']),
                'native/source dimensions')
        expected = 2 * d * (d - 1) + votes * (d - 1) + mvotes * d * (d - 1)
        require(s['prefix_send_ceiling'] == blocks * expected, 'native logical send inventory')
        require(s['fresh_prefixes'] == 3 * blocks and
                s['suffix_obligations'] == 11 * blocks, 'frame/suffix denominator')
        require(s['new_pc_entry_ceiling'] == (boot + 2) * s['tables'] + 4 * blocks,
                'bootstrap/PC inventory')
        require(s['kci_invocations'] == 4 * blocks and
                s['mosacd_skeleton_entries'] == blocks, 'native process inventory')
        for key in ('tables', 'table_regime_blocks', 'fresh_prefixes', 'suffix_obligations'):
            totals[key] += s[key]
        totals['prefix_provider_send_ceiling'] += s['prefix_send_ceiling']
        totals['core_pc_entries_planned'] += s['new_pc_entry_ceiling']
        totals['core_kci_invocations_planned'] += s['kci_invocations']
        totals['mosacd_skeleton_entries_planned'] += s['mosacd_skeleton_entries']
        require(b['sends'][s['id']] == s['prefix_send_ceiling'], 'phase sends')
    require(all(p['counts'][k] == v for k, v in totals.items()), 'aggregate counts')
    require(totals['prefix_provider_send_ceiling'] == b['sends']['total'] == 1884, 'send maximum')
    quote = F(b['input_cap']) * F(b['input_price_ceiling_USD_per_million']) + \
        F(b['completion_cap']) * F(b['output_price_ceiling_USD_per_million'])
    require(p['model_profile']['output_token_allowance'] == b['completion_cap'] and
            p['model_profile']['input_token_allowance'] == b['input_cap'], 'request token/profile cover')
    require(quote == b['per_physical_send_reservation_microUSD'] == 73728, 'exact request quote')
    for s in p['phases']:
        reserve = s['prefix_send_ceiling'] * quote
        require(reserve == b['reservations_microUSD'][s['id']] <= s['cap_microUSD'] ==
                b['phase_caps_microUSD'][s['id']], 'phase financial cover')
    require(quote * 1884 == b['reservations_microUSD']['total'] == 138903552, 'aggregate liability')
    require(sum(b['phase_caps_microUSD'].values()) + b['unallocated_microUSD'] ==
            b['hard_cap_microUSD'] == 150000000, 'hard budget')
    require(b['hard_cap_microUSD'] - b['reservations_microUSD']['total'] ==
            b['remaining_after_worst_case_microUSD'], 'headroom')
    require(p['resources']['cycle_provider_sends_hard'] == b['native_cycle_sends'] == 0 and
            p['resources']['parser_resends_hard'] == p['resources']['SDK_retries_hard'] == 0,
            'unbounded extra requests')
    require(p['resources']['native_attempt_unit'] == 'one_data_only_compute_or_no_network_suffix' and
            0 < p['resources']['native_attempt_work_seconds'] <=
            p['resources']['native_attempt_total_seconds'] and
            p['resources']['provider_IO_seconds_per_send'] == 60 and
            p['resources']['prefix_wall_rule'] == 'aggregate_phase_deadline_not_single_compute_limit',
            'defined timing units')
    require(p['counts']['core_pc_entries_planned'] + p['counts']['qualification_pc_entry_ceiling'] <=
            p['resources']['pc_entries_hard'], 'all PC effects covered')
    require(p['counts']['core_kci_invocations_planned'] + p['counts']['qualification_kci_invocations'] <=
            p['resources']['kci_invocations_hard'], 'all KCI effects covered')
    require(p['counts']['mosacd_skeleton_entries_planned'] +
            p['counts']['qualification_mosacd_skeleton_entries'] <=
            p['resources']['mosacd_skeleton_entries_hard'], 'all MosaCD skeleton effects covered')
    readers = p['classification_review']
    require(readers['target_records_max'] * readers['independent_context_reads'] <=
            readers['reader_batches'] * readers['records_per_batch'], 'complete annotation capacity')
    return totals


def mutation_checks(p, b):
    names = ['authority', 'truth', 'send', 'rate', 'cycle', 'covariance', 'serialized_covariance',
             'main_covariance', 'protected_ac_covariance', 'protected_bc_covariance',
             'copilot_votes', 'mosacd_votes', 'bootstrap', 'output_tokens', 'input_tokens']
    names += [regime + ':' + field for regime in ('Iplus', 'Iminus') for field in
              ('treatment', 'response', 'levels', 'slope', 'response_variance',
               'mean_contrast', 'clamp_other_nodes', 'target_AB')]
    names += ['timer_unit']
    for name in names:
        pp, bb = deepcopy(p), deepcopy(b)
        if name == 'authority': pp['authority']['spending'] = True
        if name == 'truth': pp['scoring']['SHD_to_hidden_graph'] = True
        if name == 'send': pp['phases'][0]['prefix_send_ceiling'] -= 1
        if name == 'rate': bb['output_price_ceiling_USD_per_million'] = '11'
        if name == 'cycle': pp['resources']['cycle_provider_sends_hard'] = 1
        if name == 'covariance': pp['reference']['regimes']['Iminus']['allowed_protected'] = ['REVERSE']
        if name == 'serialized_covariance': pp['reference']['protected']['covariance'][0][1] = '0'
        if name == 'main_covariance': pp['reference']['main']['covariance'][0][2] = 'rho'
        if name == 'protected_ac_covariance': pp['reference']['protected']['covariance'][0][2] = '0'
        if name == 'protected_bc_covariance': pp['reference']['protected']['covariance'][1][2] = '0'
        if name == 'copilot_votes': pp['lanes'][1]['votes'] += 1
        if name == 'mosacd_votes': pp['lanes'][2]['votes_per_order'] += 1
        if name == 'bootstrap': pp['lanes'][1]['bootstrap_resamples'] += 1
        if name == 'output_tokens': pp['model_profile']['output_token_allowance'] += 1
        if name == 'input_tokens': pp['model_profile']['input_token_allowance'] += 1
        if name == 'timer_unit': pp['resources']['native_attempt_unit'] = 'entire_prefix'
        if ':' in name:
            regime, field = name.split(':')
            value = {'treatment': 'C', 'response': 'C', 'levels': ['-2', '2'],
                     'slope': '0', 'response_variance': '2', 'mean_contrast': '0',
                     'clamp_other_nodes': 1, 'target_AB': 'unidentified'}[field]
            pp['reference']['regimes'][regime][field] = value
        try:
            validate(pp, bb)
            reference_checks(pp)
        except ValueError:
            continue
        raise ValueError('bad design accepted: ' + name)
    return len(names)


if __name__ == '__main__':
    here = Path(__file__).resolve().parent
    p = json.loads((here / 'protocol.json').read_text(encoding='utf-8-sig'))
    b = json.loads((here / 'budget.json').read_text(encoding='utf-8-sig'))
    print(json.dumps({'schema': 'q1.uncertainty_boundary.design_check/v2', 'tickets': p['tickets'],
                      'scope': 'planning and exact stipulated-law algebra, not native or field validation',
                      'counts': validate(p, b), 'reference': reference_checks(p),
                      'rejected_mutations': mutation_checks(p, b),
                      'input_sha256': {n: hashlib.sha256((here / n).read_bytes()).hexdigest()
                                       for n in ('protocol.json', 'budget.json', 'check_plan.py')},
                      'study_datasets': 0, 'native_fits': 0, 'provider_sends': 0,
                      'launch_authority': False}, indent=2))
