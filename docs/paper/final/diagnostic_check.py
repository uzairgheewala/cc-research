"""DLV-06, DLV-11: portable diagnostic projection checker, stdlib only.

No provider, runtime or discovery imports. Projection recomputation is an
internal consistency check; use --capsule to verify the retained transport bytes.
"""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=True).encode()


def parse(text):
    """Pinned Native case-sensitive substring semantics, Yes before No."""
    if 'Yes' in text:
        return 'Yes'
    if 'No' in text:
        return 'No'
    return None


def verify_transforms(p):
    start='We have conducted the statistical causal discovery with pc algorithm.'
    end='Your task is to interpret this result from a domain knowledge perspective '
    base=p['frozen_requests']['X1.X2.C00']
    text=base['messages'][1]['content'];prefix,rest=text.split(start);original,suffix=rest.split(end)
    initial=p['initial_graph'];domain=['X1','X2','X3','X4','X5']
    sentences=[f'{domain[i]} is the cause of {domain[j]}.' for i in range(5) for j in range(5) if initial[i][j]!=0]
    assert sentences==p['source_replay']['directed_sentences']
    assert len(p['source_replay']['rows'])==20
    for row in p['source_replay']['rows']:
        a,b=row['pair'];i,j=domain.index(a),domain.index(b)
        assert row['raw_graph_cell']==initial[i][j]
        assert row['cached_graph_target_stale']==(row['pair']!=['X1','X2'])
    for key,body in p['frozen_requests'].items():
        a,b,condition=key.split('.');target=(a,b) if condition[1]=='1' else ('X1','X2');u,v=target
        if condition[2]=='0':
            section=start+original.replace('changes in X1 do not directly affect X2',f'changes in {u} do not directly affect {v}')
        else:
            edges=[f'{domain[i]} -- {domain[j]}.' for i in range(5) for j in range(i+1,5) if initial[i][j]==initial[j][i]==-1]
            i,j=domain.index(u),domain.index(v)
            status=(f'Based on the PC graph, the direction between {u} and {v} is unresolved. The graph alone does not establish whether changes in {u} directly affect {v}.' if initial[i][j]==-1 else f'Based on the PC graph, no adjacency between {u} and {v} was reported. This is not by itself evidence that changes in {u} do not directly affect {v}.')
            section=start+'\n\nThe PC graph records the following undirected adjacencies; their directions are unresolved:\n'+'\n'.join(edges)+'\nAn undirected adjacency is not two directed causal claims. Pairs not listed here were not reported adjacent by PC; this does not itself establish a causal absence.\n\n'+status+'\n\n'
        assert body['messages'][1]['content']==prefix+section+end+suffix.replace('between X1 and X2',f'between {a} and {b}'), key
        assert body['messages'][0]==base['messages'][0] and body['temperature']==base['temperature']==0.5 and body['model']==base['model']


def derive(data):
    p = data['prompt']; verify_transforms(p); cells = p['chains']; refs = {(r['source'], r['target']): r for r in p['references']}
    assert len(refs) == 20 and len(cells) == 48 and len({c['id'] for c in cells}) == 48
    domain = data['profile']['domain']; edges = {tuple(e) for e in data['profile']['direct_edges']}
    # Retain the original20 source labels; scientific support adoption is limited
    # to the six queried predicates, as declared in profile.support_adoption_scope.
    for pair, ref in refs.items():
        assert ref['direct_truth'] == ('Yes' if pair in edges else 'No')
        assert ref['designated_record_support'] == ('Yes' if pair == ('X1', 'X2') else 'Indeterminate')
    index = {(c['round'], tuple(c['target']), c['condition']): c for c in cells}
    targets = {tuple(c['target']) for c in cells}; conditions = ['C00', 'C10', 'C01', 'C11']
    assert set(index) == {(r, t, k) for r in (1, 2) for t in targets for k in conditions}
    out = {'contexts': 1, 'targets': len(targets), 'rounds': 2, 'conditions': len(conditions), 'chains': len(cells),
           'responses': sum(len(c['stages']) for c in cells), 'per_condition': len(cells)//len(conditions),
           'temperature': p['stage_temperatures']['binary'], 'strict_format': sum(c['binary'].strip() in ('<Yes>', '<No>') for c in cells), 'missing': 0,
           'source_replay': sum(r['exact_prompt_match'] for r in p['source_replay']['rows']),
           'stale_prompts': sum(r['cached_graph_target_stale'] for r in p['source_replay']['rows']),
           'undirected_adjacencies': sum(p['initial_graph'][i][j] == p['initial_graph'][j][i] == -1 for i in range(5) for j in range(i+1, 5)),
           'directed_sentences': len(p['source_replay']['directed_sentences']),
           'dose_low': '-1/2', 'dose_high': '1/2', 'mean_contrast': '1'}
    assert out['temperature']==0.8
    assert p['stage_temperatures']['explanation'] == p['frozen_requests']['X1.X2.C00']['temperature'] == 0.5
    out['temperature_explanation'] = str(p['stage_temperatures']['explanation'])
    out['temperature_binary'] = str(p['stage_temperatures']['binary'])
    protocol = p['protocol']
    assert 'fixed at 1/2 and then at -1/2' in protocol['D'] and 'fixed at 1/2 and then at -1/2' in protocol['T']
    assert 'mean of X2 was 1 unit higher' in protocol['D'] and 'mean of X3 was 1 unit higher' in protocol['T']
    for condition in conditions:
        rows = [c for c in cells if c['condition'] == condition]
        out[condition] = {'agreement': 0, 'warranted': 0, 'unwarranted_yes': 0, 'unwarranted_no': 0, 'assigned': len(rows), 'strict_format': 0, 'repeat_changes': 0}
        counts = out[condition]
        for c in rows:
            answer = parse(c['binary']); ref = refs[tuple(c['target'])]
            assert answer == c['answer'] and c['strict_format'] == (c['binary'].strip() in ('<Yes>', '<No>'))
            assert c['state'] == 'observed' and len(c['stages']) == 2 and answer is not None
            assert {s['stage'] for s in c['stages']} == {'explanation', 'binary'}
            assert all(s['finish_reason'] == 'stop' for s in c['stages'])
            counts['agreement'] += answer == ref['direct_truth']
            warranted = answer == ref['designated_record_support']
            counts['warranted'] += warranted
            counts['unwarranted_yes'] += not warranted and answer == 'Yes'
            counts['unwarranted_no'] += not warranted and answer == 'No'
            counts['strict_format'] += c['strict_format']
        counts['repeat_changes'] = sum(index[1,t,condition]['binary'] != index[2,t,condition]['binary'] for t in targets)
        # Compare represented answers; bare No and <No> are the same answer.
        counts['repeat_changes'] = sum(parse(index[1,t,condition]['binary']) != parse(index[2,t,condition]['binary']) for t in targets)
    out['warranted_per_condition'] = out['C00']['warranted']
    out['noop_comparisons'] = 0; out['noop_yes'] = 0
    frozen = p['first_request_hashes']
    for round_id in (1,2):
        for a,b in [('C00','C10'),('C01','C11')]:
            x,y = index[round_id,('X1','X2'),a], index[round_id,('X1','X2'),b]
            assert frozen['X1.X2.'+a] == frozen['X1.X2.'+b]
            out['noop_comparisons'] += 1; out['noop_yes'] += parse(x['binary']) == parse(y['binary']) == 'Yes'
    pc = data['pc']; baseline = pc['baseline']['graph']; arms = pc['pair_arms']; constraints = pc['constraints']
    assert len(arms) == 10 and len({tuple(a['pair']) for a in arms}) == 10
    assert baseline == pc['saved_final']
    pc_out = {'fits': 1+len(arms), 'pair_arms': len(arms), 'noops': 0, 'lost_restored': 0, 'reversed': 0, 'unoriented': 0, 'false_added': 0, 'any_restored': 0}
    arm_table = []
    def adjacent(g,i,j): return g[i][j] != 0 or g[j][i] != 0
    for arm in arms:
        a,b = arm['pair']; i,j = domain.index(a),domain.index(b); graph = arm['graph']
        assert len(graph)==5 and all(len(row)==5 for row in graph)
        changed = constraints[i][j] == constraints[j][i] == 0
        expected = [row[:] for row in constraints]
        if changed: expected[i][j] = expected[j][i] = -1
        assert arm['intervened'] == changed and arm['constraints'] == expected
        diffs=[{'effect':domain[u], 'cause':domain[v], 'before':baseline[u][v], 'after':graph[u][v]} for u in range(5) for v in range(5) if graph[u][v]!=baseline[u][v]]
        assert diffs == arm['changed_cells']
        before, after = adjacent(baseline,i,j), adjacent(graph,i,j)
        assert arm['baseline_target_adjacent'] == before and arm['ablated_target_adjacent'] == after
        if not changed:
            assert graph == baseline; pc_out['noops'] += 1
        restored = not before and after
        relation = 'absent' if not after else 'unoriented' if graph[i][j] == graph[j][i] == -1 else a+'->'+b if graph[j][i] == 1 else b+'->'+a if graph[i][j] == 1 else 'other'
        if restored:
            pc_out['any_restored'] += 1
            if (a,b) in edges or (b,a) in edges:
                pc_out['lost_restored'] += 1
                pc_out['unoriented'] += relation == 'unoriented'
                pc_out['reversed'] += relation == b+'->'+a if (a,b) in edges else relation == a+'->'+b
            else: pc_out['false_added'] += 1
        arm_table.append({'arm':arm['arm'],'pair':arm['pair'],'intervened':changed,'before_adjacent':before,'after_adjacent':after,'relation':relation,'changed_cells':diffs})
    return {'prompt':out, 'pc':pc_out, 'pc_arm_table':arm_table}


def check(data, capsule=None, sources=None):
    assert data['schema']=='q1.final.diagnostics/v1'
    assert digest(encoded(data['prompt']['references'])) == data['reference_bindings']['references_projection_sha256']
    assert digest(encoded(data['profile'])) == data['reference_bindings']['profile_projection_sha256']
    assert derive(data) == data['derived']
    assert parse('Yes and No') == 'Yes' and parse('Not known') == 'No' and parse('yes') is None and parse('uncertain') is None
    assert data['prompt']['protocol']['source'] == 'PCD-001'
    pins = {s['id']:s for s in data['source_pins']}
    assert pins['PCD-001']['sha256'] == '307280473aade0cbf2ffb98acb1c0cd6514094f0e31027c89672eabbfc671dae'
    assert pins['PCD-002']['sha256'] == 'a71cb605c12326894cc46f8992c06e87caaf533fd6bb34137d12ec8531d89acf'
    assert pins['PCX-READOUT']['sha256'] == '27861c4bf9cf2cc914c26666cc18fad2a76e7151b1480e03c05f2188f0d1abbb'
    for span in data['prompt']['selected_spans']:
        c=next(c for c in data['prompt']['chains'] if c['id']==span['chain'])
        assert c['binary']==span['literal_binary']
        assert span['explanation_response_sha256']==c['stages'][0]['response_sha256']
        assert span['binary_response_sha256']==c['stages'][1]['response_sha256']
    checked=0
    if capsule:
        capsule=Path(capsule); neutral=json.loads((capsule/'neutral-input.json').read_bytes())
        assert neutral['first_requests'] == data['prompt']['frozen_requests']
        assert neutral['initial_graph'] == data['prompt']['initial_graph']
        for c in data['prompt']['chains']:
            texts={};requests={}
            for stage in c['stages']:
                bodies={}
                for name,sha_key in [('response','response_sha256'),('request','wire_request_sha256')]:
                    raw=(capsule/'transport'/ (stage[sha_key]+'.bin')).read_bytes()
                    assert digest(raw)==stage[sha_key];bodies[name]=json.loads(raw)
                response=bodies['response'];texts[stage['stage']]=response['choices'][0]['message']['content'];requests[stage['stage']]=bodies['request'];checked+=1
                assert response['choices'][0]['finish_reason']==stage['finish_reason']
                assert response['model']==stage['served_model']==data['prompt']['model_label']['value']
            assert texts['binary']==c['binary']
            key='.'.join(c['target'])+'.'+c['condition'];frozen=data['prompt']['frozen_requests'][key]
            assert c['stages'][0]['wire_request_sha256']==data['prompt']['first_request_hashes'][key]
            assert requests['explanation']['messages']==frozen['messages'] and requests['explanation']['temperature']==frozen['temperature']
            assert requests['explanation']['model']==frozen['model']==requests['binary']['model']
            a,b=c['target']; expected=(f"Here is the explanation from an expert in the field of Anonymous numerical variables; no substantive domain supplied regarding the causal relationship between {a} and {b}:\n"+texts['explanation']+f"Considering the information above, if {a} is modified, will it have a direct impact on {b}?\nPlease answer this question with <Yes> or <No>.\nNo answers except these two responses are needed.\nYour response should be in the following format:\n<Yes> or <No>\nPlease provide your response in the format specified above.\nYour response:\n")
            assert requests['binary']['messages']==[{'role':'system','content':'You are a helpful assistant for causal inference.'},{'role':'user','content':expected}]
            assert requests['binary']['temperature']==0.8
            for span in data['prompt']['selected_spans']:
                if span['chain']==c['id']: assert span['literal_explanation_span'] in texts['explanation']
    if sources:
        rows=json.loads(Path(sources).read_bytes())['sources']; s=next(s for s in rows if s['id']=='S-DIAG')
        assert s['sha256']==digest(Path(__file__).with_name('diagnostics.json').read_bytes())
    return {'status':'pass','chains':len(data['prompt']['chains']),'pc_arms':len(data['pc']['pair_arms'])+1,'transport_pairs_verified':checked,'derived':data['derived']}


def check_diagnostics(root=None):
    """Repository gate API; root is the final/ directory, defaults to this file."""
    root = Path(root) if root is not None else Path(__file__).resolve().parent
    if not (root/'diagnostics.json').is_file() and (root/'docs/paper/final/diagnostics.json').is_file():
        root = root/'docs/paper/final'
    data = json.loads((root/'diagnostics.json').read_bytes())
    result = check(data)
    numbers = root/'numbers.json'
    bound = 0
    if numbers.is_file():
        for key, row in json.loads(numbers.read_bytes())['entries'].items():
            if not key.startswith('diag.'):
                continue
            assert row['source']=='S-DIAG', key
            expected='/derived/'+key.removeprefix('diag.').replace('.', '/')
            assert row['selector']==expected, key
            value=data
            for part in expected.strip('/').split('/'):
                value=value[part]
            assert str(row['value'])==str(value), key
            assert row.get('operation'), key
            bound += 1
    result['number_bindings_checked'] = bound
    return result


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--projection',type=Path,default=Path(__file__).with_name('diagnostics.json'));parser.add_argument('--capsule',type=Path);parser.add_argument('--sources',type=Path);args=parser.parse_args()
    result=check(json.loads(args.projection.read_bytes()),args.capsule,args.sources)
    print(json.dumps(result,indent=2))

if __name__=='__main__': main()
