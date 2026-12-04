"""Stdlib exact derivation from recovered laws, graph classes and numeric records.

No study code, outcome flags, provider text, random data or native learner import.
"""
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path
import hashlib,json

NODES=['A','B','C']
PAIRS=[(a,b)for a in NODES for b in NODES if a!=b]
REQUIRED_CLASS={'acyclic','fully observed','independent Gaussian noises','general positive error variances','faithful','no selection'}


def inverse(matrix):
    n=len(matrix)
    a=[[F(x)for x in row]+[F(i==j)for j in range(n)]for i,row in enumerate(matrix)]
    for c in range(n):
        p=next((i for i in range(c,n)if a[i][c]),None)
        if p is None:raise ValueError('singular_covariance_or_equations')
        a[c],a[p]=a[p],a[c]
        div=a[c][c];a[c]=[x/div for x in a[c]]
        for i in range(n):
            if i!=c:
                factor=a[i][c];a[i]=[x-factor*y for x,y in zip(a[i],a[c])]
    return [row[n:]for row in a]


def acyclic(edges):
    remaining=set(NODES)
    while remaining:
        roots={n for n in remaining if not any(b==n and a in remaining for a,b in edges)}
        if not roots:return False
        remaining-=roots
    return True


def d_separated(edges,x,y,condition):
    ancestors={x,y}|set(condition)
    changed=True
    while changed:
        larger=ancestors|{a for a,b in edges if b in ancestors}
        changed=larger!=ancestors;ancestors=larger
    moral={n:set()for n in ancestors}
    for a,b in edges:
        if a in ancestors and b in ancestors:moral[a].add(b);moral[b].add(a)
    for child in ancestors:
        parents=[a for a,b in edges if b==child and a in ancestors]
        for a,b in combinations(parents,2):moral[a].add(b);moral[b].add(a)
    reached={x};frontier=[x]
    while frontier:
        at=frontier.pop()
        for other in moral[at]-set(condition)-reached:reached.add(other);frontier.append(other)
    return y not in reached


def gaussian_ci(sigma,x,y,condition):
    ix=NODES.index(x);iy=NODES.index(y);s=[NODES.index(n)for n in condition]
    residual=sigma[ix][iy]
    if s:
        inv=inverse([[sigma[a][b]for b in s]for a in s])
        residual-=sum(sigma[ix][a]*inv[i][j]*sigma[b][iy]for i,a in enumerate(s)for j,b in enumerate(s))
    return residual==0


def scm_witness(sigma,edges):
    beta=[[F(0)for _ in NODES]for _ in NODES];noise=[]
    for i,node in enumerate(NODES):
        parents=[NODES.index(a)for a,b in edges if b==node]
        if parents:
            inv=inverse([[sigma[a][b]for b in parents]for a in parents])
            for j,parent in enumerate(parents):beta[i][parent]=sum(inv[j][k]*sigma[p][i]for k,p in enumerate(parents))
        var=sigma[i][i]-sum(beta[i][p]*sigma[p][i]for p in parents)
        if var<=0:raise ValueError('nonpositive_noise')
        noise.append(var)
    transport=inverse([[F(i==j)-beta[i][j]for j in range(3)]for i in range(3)])
    implied=[[sum(transport[i][k]*noise[k]*transport[j][k]for k in range(3))for j in range(3)]for i in range(3)]
    if implied!=sigma:raise ValueError('covariance_witness_disagreement')
    return beta,noise


def derive_reference(block):
    if set(block['accepted_class'])!=REQUIRED_CLASS:raise ValueError('unsupported_accepted_class')
    law=block['law']
    if law['nodes']!=NODES or law['family']!='centered multivariate Gaussian' or any(F(x)for x in law['mean']):
        raise ValueError('unsupported_law')
    sigma=[[F(x)for x in row]for row in law['covariance']]
    if len(sigma)!=3 or any(len(r)!=3 for r in sigma)or any(sigma[i][j]!=sigma[j][i]for i in range(3)for j in range(3)):
        raise ValueError('covariance_shape')
    # Six exact pair/conditioning assertions characterize this three-node CI pattern.
    queries=[(a,b,s)for a,b in combinations(NODES,2)for s in((),tuple(n for n in NODES if n not in(a,b)))]
    ci=[{'pair':[a,b],'condition':list(s),'independent':gaussian_ci(sigma,a,b,s)}for a,b,s in queries]
    candidates=[];all_dags=0
    for bits in product((False,True),repeat=len(PAIRS)):
        edges=[edge for edge,yes in zip(PAIRS,bits)if yes]
        if not acyclic(edges):continue
        all_dags+=1
        if any(d_separated(edges,a,b,s)!=gaussian_ci(sigma,a,b,s)for a,b,s in queries):continue
        beta,noise=scm_witness(sigma,edges)
        candidates.append({'edges':[list(e)for e in edges],
            'beta_effect_row':[[str(x)for x in row]for row in beta],
            'noise_variances':[str(x)for x in noise]})
    assert all_dags==25
    intervention=block['intervention_record'];admitted=[]
    for candidate in candidates:
        if intervention:
            treatment=intervention['treatment'];response=intervention['response']
            if treatment==response or treatment not in NODES or response not in NODES:raise ValueError('intervention_target')
            other=set(NODES)-{treatment,response}
            if set(intervention['other_endogenous_clamps'])!=other:raise ValueError('incomplete_full_clamp')
            if F(intervention['mean_contrast'])==0:raise ValueError('zero_clamp_requires_separate_identification_rule')
            if not all(F(v)==0 for v in intervention['other_endogenous_clamps'].values()):raise ValueError('unsupported_nonzero_clamp')
            levels=[F(x)for x in intervention['levels']]
            if len(levels)!=2 or levels[0]==levels[1]:raise ValueError('intervention_levels')
            means=[F(intervention['response_mean'][str(level)])for level in levels]
            if means[1]-means[0]!=F(intervention['mean_contrast']):raise ValueError('reported_mean_contrast')
            # With all other endogenous variables clamped, a nonzero response
            # requires the direct edge. Linear-Gaussian equations give a concrete
            # compatible witness, not an exhaustive functional-SCM enumeration.
            if [treatment,response]not in candidate['edges']:continue
            i=NODES.index(response);j=NODES.index(treatment)
            beta=F(candidate['beta_effect_row'][i][j])
            if [beta*x for x in levels]!=means:continue
            if F(candidate['noise_variances'][i])!=F(intervention['response_variance']):continue
        admitted.append(candidate)
    if not admitted:raise ValueError('no_constructed_compatible_reference')
    return {'state':'qualified_conditional','all_acyclic_graphs_enumerated':all_dags,
            'observational_ci':ci,'observational_graph_models':candidates,'admitted_graph_models':admitted,
            'premise_scope':'Recorded faithful fully observed Gaussian law and qualified nonzero full-clamp record; no hidden selected DAG or receiver-only authentication.'}


def valid_matrix(value,allowed):
    return type(value)is list and len(value)==3 and all(type(r)is list and len(r)==3 and all(type(v)is int and v in allowed for v in r)for r in value)


def graph_compatible(matrix,model):
    edges=set(map(tuple,model['edges']))
    for i,a in enumerate(NODES):
        for j,b in enumerate(NODES):
            if i==j:continue
            forward,reverse=matrix[j][i],matrix[i][j]
            if forward==1 and(a,b)not in edges:return False
            if forward==-1 and(a,b)not in edges and(b,a)not in edges:return False
            if forward==reverse==0 and((a,b)in edges or(b,a)in edges):return False
    return True


def authority_compatible(required,forbidden,model):
    edges=set(map(tuple,model['edges']))
    return set(map(tuple,required))<=edges and not(set(map(tuple,forbidden))&edges)


def derive(projection):
    blocks={};unknown=[]
    for block in projection['blocks']:
        try:blocks[block['id']]=derive_reference(block)
        except(ValueError,KeyError,TypeError,ZeroDivisionError)as error:
            blocks[block['id']]={'state':'held','reason':str(error)};unknown.append({'block':block['id'],'reason':str(error)})
    source_blocks={b['id']:b for b in projection['blocks']};rows=[];by_id={}
    for record in projection['endpoints']:
        row={k:record[k]for k in('id','block','arm','repetition','policy')}
        try:
            if record['recorded_state']!='complete':raise ValueError('endpoint_not_complete')
            if record['graph_coordinate']!='effect_row' or record['constraint_coordinate']!='cause_row_effect_column':raise ValueError('coordinate')
            graph=record['graph'];matrix=record['constraint_matrix'];effective=record['effective_authority']
            if not valid_matrix(graph,{-1,0,1})or not valid_matrix(matrix,{-1,0,1}):raise ValueError('matrix')
            required=sorted([[a,b]for i,a in enumerate(NODES)for j,b in enumerate(NODES)if i!=j and matrix[i][j]==1])
            forbidden=sorted([[a,b]for i,a in enumerate(NODES)for j,b in enumerate(NODES)if i!=j and matrix[i][j]==0])
            if not effective or required!=effective['required']or forbidden!=effective['forbidden']:raise ValueError('effective_authority_mismatch')
            raw=effective['raw_endpoint_marks']
            if not valid_matrix(raw,{-1,0,1}):raise ValueError('raw_endpoint_shape')
            decoded=[[1 if raw[i][j]==1 else -1 if raw[i][j]==raw[j][i]==-1 else 0 for j in range(3)]for i in range(3)]
            if decoded!=graph:raise ValueError('raw_endpoint_decoder_disagreement')
            reference=blocks[record['block']]
            if reference['state']!='qualified_conditional':raise ValueError('reference_held')
            models=reference['admitted_graph_models'];a,b=source_blocks[record['block']]['target'];i=NODES.index(a);j=NODES.index(b)
            presence=[([a,b]in m['edges']or[b,a]in m['edges'])for m in models]
            required_adjacency=all(presence)
            forced=[edge for edge in([a,b],[b,a])if all(edge in m['edges']for m in models)]
            supported=[];unsupported=[]
            for cause,effect in((a,b),(b,a)):
                value=matrix[NODES.index(cause)][NODES.index(effect)]
                if value==-1:continue
                values=[([cause,effect]in m['edges'])for m in models]
                justified=all(values)if value==1 else not any(values)
                (supported if justified else unsupported).append({'direction':[cause,effect],'value':value})
            row.update(state='derived',graph_compatible=any(graph_compatible(graph,m)for m in models),
                authority_compatible=any(authority_compatible(required,forbidden,m)for m in models),
                target_required_adjacency=required_adjacency,
                target_adjacency_retained=(graph[i][j]!=0 or graph[j][i]!=0)if required_adjacency else None,
                target_identified_direction=forced[0]if len(forced)==1 else None,
                target_identified_direction_retained=(graph[NODES.index(forced[0][1])][NODES.index(forced[0][0])]==1 and graph[NODES.index(forced[0][0])][NODES.index(forced[0][1])]==0)if len(forced)==1 else None,
                supported_target_constraints=supported,unsupported_target_constraints=unsupported,
                numeric_authority_and_endpoint_consistent=True)
        except(ValueError,KeyError,TypeError)as error:
            row.update(state='held',reason=str(error));unknown.append({'endpoint':record['id'],'reason':str(error)})
        rows.append(row);by_id[row['id']]=(record,row)
    summary={}
    for arm in('binary','ternary'):
        actual=[r for r in rows if r['arm']==arm and r['policy']=='actual']
        good=[r for r in actual if r['state']=='derived']
        controls=[r for r in good if r['target_identified_direction']]
        abstain=[r for r in rows if r['arm']==arm and r['policy']=='always_abstain'and r.get('target_identified_direction')]
        summary[arm]={'assigned_actual_graphs':len(actual),'derived_actual_graphs':len(good),
            'incompatible_actual_graphs':sum(not r['graph_compatible']for r in good),
            'unsupported_new_target_constraints':sum(len(r['unsupported_target_constraints'])for r in good),
            'supported_new_target_constraints':sum(len(r['supported_target_constraints'])for r in good),
            'target_direction_assignments':2*len(actual),
            'identified_target_graphs':len(controls),'identified_target_directions_retained':sum(r['target_identified_direction_retained']for r in controls),
            'always_abstain_identified_directions_retained':sum(r['target_identified_direction_retained']for r in abstain)}
    shams=[];suppression=[];pairs=[]
    for b in source_blocks:
        for repetition in(1,2):
            paired=[]
            for arm in('binary','ternary'):
                actual=by_id.get(f'{b}.r{repetition}.{arm}.actual')
                sham=by_id.get(f'{b}.r{repetition}.{arm}.sham')
                match=None if not actual or not sham else all(actual[0][k]==sham[0][k]for k in('graph','constraint_matrix','effective_authority'))
                shams.append({'block':b,'repetition':repetition,'arm':arm,'exact_numeric_sham':match})
                paired.append(actual)
            never=by_id.get(f'{b}.r{repetition}.binary.never_forbid');ternary=paired[1]
            equal=None if not never or not ternary else never[0]['graph']==ternary[0]['graph']
            suppression.append({'block':b,'repetition':repetition,'graphs_equal':equal})
            if all(pair and pair[1]['state']=='derived'for pair in paired):
                old,new=(pair[1]['graph_compatible']for pair in paired)
                pairs.append({'block':b,'repetition':repetition,'compatibility_improved':not old and new,
                              'compatibility_worsened':old and not new,'compatibility_tied':old==new})
    return {'schema':'q1.boundary_standalone_derivation/v1','source_projection_sha256':hashlib.sha256(json.dumps(projection,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()).hexdigest(),
            'scope':'conditional model/constraint/graph arithmetic from recorded numeric objects, not native refit, prompt-reader verification or scientific-source authentication',
            'references':blocks,'endpoint_derivations':rows,'summary':summary,'shams':shams,
            'suppression_comparisons':suppression,'paired_actual_graphs':pairs,
            'aggregate':{'numeric_endpoints':len(rows),'derived_endpoints':sum(r['state']=='derived'for r in rows),
                         'shams_equal':sum(r['exact_numeric_sham']is True for r in shams),
                         'suppression_graphs_equal':sum(r['graphs_equal']is True for r in suppression),
                         'paired_compatibility_improvements':sum(r['compatibility_improved']for r in pairs),
                         'recovery_block_count':len({r['block']for r in pairs if r['compatibility_improved']}),
                         'recovery_blocks':sorted({r['block']for r in pairs if r['compatibility_improved']}),
                         'paired_compatibility_worsenings':sum(r['compatibility_worsened']for r in pairs),
                         'paired_compatibility_ties':sum(r['compatibility_tied']for r in pairs)},
            'unknowns':unknown,'new_native_fits':0,'new_provider_calls':0,'new_scientific_data':False}


if __name__=='__main__':
    root=Path(__file__).resolve().parent
    projection=json.loads((root/'boundary_numeric_objects.json').read_text(encoding='utf-8'))
    result=derive(projection)
    (root/'B_DERIVATION.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'aggregate':result['aggregate'],'summary':result['summary'],'unknowns':result['unknowns']},indent=2))
