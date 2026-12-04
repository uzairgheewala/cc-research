"""DLV-06/11: check finite qualification projections; not original authentication."""
from fractions import Fraction
import json
from pathlib import Path

def check(here=None):
    here=Path(here or Path(__file__).resolve().parent)
    p=json.loads((here/'qualification-results.json').read_text(encoding='utf8'))
    def require(ok,message):
        if not ok:raise ValueError(message)
    rows=p['initial']['rows'];summary=p['initial']['summary']
    for method in ('candidate','comparator'):
        rs=[r for r in rows if r['method']==method];m=summary[method]
        require(len(rs)==m['assigned'],'qualification frame')
        require(len({r['case']for r in rs})==len(rs),'duplicate qualification assignment')
        matches=[r for r in rs if r['actual']in r['reference_allowed']]
        require(len(matches)==m['original_key_matches'],'original literal key conformance')
        unique=[r for r in rs if r['reference_qualified']]
        require(len(unique)==m['unique_reference_cases'],'preoutput reference exclusion')
        require(sum(r['actual']in r['reference_allowed']for r in unique)==m['unique_reference_matches'],'preoutput literal subset')
    require(len(rows)==p['initial']['assessment_count'],'assessment units')
    assignments={r['case']for r in rows}
    partition=p['postoutput']['partition']
    flat=[c for cases in partition.values()for c in cases]
    require(len(flat)==len(set(flat))and set(flat)==assignments,'postoutput reference partition')
    for r in rows:
        if r['case']in partition['unique_qualified']:
            require(r['actual']in r['reference_allowed'],'screened subset agreement')
    a=p['targeted_amendment'];require(a['fresh_validation']is False,'exposed amendment status')
    require(len(a['rows'])==a['assessments'],'targeted assignment count')
    require(len({(r['case'],r['method'])for r in a['rows']})==len(a['rows']),'duplicate targeted assignment')
    for r in a['rows']:
        require(r['actual']in r['allowed'],'targeted contract control '+r['case'])
        require(r['passed']is True,'targeted recorded outcome')
    require(p['release']['field_accuracy_established']is False,'finite qualification scope')
    count=0
    for key,n in json.loads((here/'numbers.json').read_text(encoding='utf8'))['entries'].items():
        if n['source']!='S-QUALIFICATION':continue
        value=p
        for token in n['selector'].strip('/').split('/'):
            value=value[int(token)]if isinstance(value,list)else value[token]
        if n['operation'].startswith('length'):value=len(value)
        require(Fraction(str(value))==Fraction(n['value']),'qualification binding '+key);count+=1
    return {'status':'passed','initial_assessments':len(rows),'targeted_exposed_assessments':a['assessments'],'bound_numbers':count,'scope':'projection, reference disposition and registry consistency; no new procedure execution or raw premise authentication'}

if __name__=='__main__':print(json.dumps(check(),indent=2))
