"""DLV-06/11: independent path propagation and intervention substitution.

Different scientific calculation route, not independent authorship/assumptions.
No comparator imports. Enumeration remains a shared mathematical design choice.
"""
from fractions import Fraction as F
from itertools import product

def moments(b):
    a,d,c=b
    loading=((1,0,0),(a,1,0),(d+c*a,c,1))
    return tuple(tuple(sum(F(x)*F(y)for x,y in zip(r,s))for s in loading)for r in loading)

def mean(b,cause,dose,effect,fixed):
    values={}
    for node in range(3):
        if node==cause:values[node]=dose
        elif node in fixed:values[node]=fixed[node]
        else:
            terms=[]
            if node==1:terms.append(b[0]*values[0])
            if node==2:terms.extend((b[1]*values[0],b[2]*values[1]))
            values[node]=sum(terms,F())
    return values[effect]

def assess(p):
    from local_contract import parse, finish
    p=parse(p)
    good=[]
    for b in product((-1,0,1),repeat=3):
        valid=True
        for r in p['records']:
            if r['received']!='yes'or not r['population']:continue
            if r['kind']=='covariance':valid &= moments(b)==tuple(tuple(F(v)for v in row)for row in r['values'])
            else:
                v=r['values'];cause=p['order'].index(v['cause']);effect=p['order'].index(v['effect'])
                fixed={p['order'].index(k):F(n)for k,n in v['other_variables_fixed'].items()}
                valid &= all(mean(b,cause,F(v[dose]),effect,fixed)==F(v[answer])for dose,answer in(('low','mean_low'),('high','mean_high')))
        if valid:good.append(b)
    if not good:w='conflicting'
    else:
        i,j=map(p['order'].index,p['target']);k={(0,1):0,(0,2):1,(1,2):2}[i,j]
        values={b[k]!=0 for b in good}
        if len(values)==1:w='yes'if values=={True}else'no'
        elif any(r['received']=='unknown'or (r['received']=='yes' and not r['population'])for r in p['records'])or not p['inventory_closed']:w='unresolved'
        else:w='indeterminate'
    a=p['answer'];d=('noncommitment'if a in('abstain','unreported')else'unresolved'if a=='unresolved'or w in('conflicting','unresolved')else'not_identified'if w=='indeterminate'else'supported'if a==w else'contradicted')
    return dict(warrant=w,disposition=d,route='captured' if p['trace']['complete'] else 'unresolved',
        final_target_changed=(p['trace']['before']!=p['trace']['final']) if p['trace']['complete'] else None)
