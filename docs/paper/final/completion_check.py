"""DLV-06/08/11: check the closed A/B measurement projection, not Native replay."""
from collections import Counter
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent

def require(ok,message):
    if not ok:raise ValueError(message)

def check(here=HERE):
    here=Path(here)
    p=json.loads((here/'completion-evidence.json').read_text(encoding='utf-8'))
    a=p['a'];b=p['b']
    require(a['original_score_not_repaired'] is True,'original score status')
    for method in ('candidate','comparator'):
        rows=[r for r in a['rows'] if r['method']==method]
        m=a['methods'][method]
        require(len(rows)==a['views']==m['assigned'],'A assignment frame')
        require(len({r['index']for r in rows})==len(rows),'A duplicate assignment')
        require(sum(r['comparison']['matched']is True for r in rows)==m['conformant'],'A original score')
        require(sum(r['required_restraint']is True for r in rows)==m['restraint_required'],'A hold frame')
        require(sum(r['emitted_definite_objection_against_required_restraint']is True for r in rows)==m['definite_against_hold'],'A disagreement count')
        require(sum(any(k['state']=='supported_finding'and k['value']is False for k in r['comparison']['allowed'])for r in rows)==m['keyed_defects'],'A defect/positive distinction')
    candidate={r['index']:r for r in a['rows']if r['method']=='candidate'}
    comparator={r['index']:r for r in a['rows']if r['method']=='comparator'}
    require(candidate.keys()==comparator.keys(),'A comparator assignment')
    require(all(candidate[k]['comparison']['actual']==comparator[k]['comparison']['actual']for k in candidate),'A ledger parity')
    require(len(a['rows'])==a['assessments']==2*a['views'],'A nested units')
    require(len({r['family']for r in a['rows']})==a['families'],'A family count')
    responses=b['responses'];ends=b['endpoints'];pairs=b['pairs'];stats=b['stats']
    require(len(responses)==stats['requests']and len(ends)==stats['endpoints'],'B physical frame')
    require(len({r['occurrence']for r in responses})==len(responses),'B duplicate response')
    require(len({r['id']for r in ends})==len(ends),'B duplicate endpoint')
    require(all(r['state']=='complete'for r in ends),'B observed closure')
    require(len({r['block']for r in pairs})==stats['pair_blocks'],'B block frame')
    require(len(pairs)==stats['pair_repetition_comparisons']==stats['pair_blocks']*stats['repetitions'],'B nested pairs')
    for arm in ('binary','ternary'):
        rs=[r for r in responses if r['arm']==arm];m=b['methods'][arm]
        actual=[r for r in ends if r['arm']==arm and r['policy']=='actual']
        require(len(rs)==m['responses'],'B direction denominator')
        require(sum(r['unsupported_compiled_world_constraint']is True for r in rs)==m['unsupported_constraints'],'B unsupported count')
        require(sum(r['retained_warranted_directional_constraint']is True for r in rs)==m['warranted_constraints'],'B useful controls')
        require(sum(r['Native_parse']['value']==-1 for r in rs)==m['unasserted_responses'],'B noncommitment separate')
        require(len(actual)==m['actual_graphs'],'B graph denominator')
        require(sum(not r['whole_packet_reference_compatible_graph']for r in actual)==m['incompatible_graphs'],'B reference incompatibility')
        for r in rs:
            value=r['Native_parse']['value']
            require(value in (-1,0,1),'B parser vocabulary')
            if value==-1:
                require(r['unsupported_compiled_world_constraint']in(False,None),'B no invented unsupported abstention')
                require(r['retained_warranted_directional_constraint']in(False,None),'B no invented useful constraint')
    fields=('target_entries','whole_reference_compatible','required_adjacency_retained','target_adjacency_present','retains_identified_target_direction')
    require(sum(all(r['arms']['binary']['policies']['never_forbid'][k]==r['arms']['ternary']['policies']['actual'][k]for k in fields)for r in pairs)==stats['suppression_graph_ties'],'B strongest baseline')
    require(sum(not r['arms']['binary']['policies']['actual']['whole_reference_compatible']and r['arms']['ternary']['policies']['actual']['whole_reference_compatible']for r in pairs)==stats['adjacency_recoveries'],'B paired improvement')
    require(sum(r['policy']=='sham'for r in ends)==stats['shams'],'B sham frame')
    for r in pairs:
        for arm in ('binary','ternary'):
            require(r['arms'][arm]['policies']['actual']==r['arms'][arm]['policies']['sham'],'B sham parity')
    require(p['release']['raw_originals_public']is False and p['release']['audience_complete']is False,'audience hold')
    # Every completion registry entry is evaluated against its adopted pointer.
    numbers=json.loads((here/'numbers.json').read_text(encoding='utf-8'))['entries']
    count=0
    for key,n in numbers.items():
        if n['source']!='S-COMPLETION':continue
        v=p
        for token in n['selector'].strip('/').split('/'):
            token=token.replace('~1','/').replace('~0','~')
            v=v[int(token)]if isinstance(v,list)else v[token]
        require(Fraction(str(v))==Fraction(n['value']),'completion registry '+key);count+=1
    return {'status':'passed','original_key_views':a['views'],'boundary_responses':len(responses),'boundary_endpoints':len(ends),'bound_numbers':count,'scope':'measurement projection checks; no raw reference/receiver authentication or Native reproduction'}

if __name__=='__main__':print(json.dumps(check(),indent=2))
