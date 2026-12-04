"""DLV-06/11: ordinary finite-constraint composition with shared qualification.

This is a source-informed adapted comparator, NOT released prior-author code.
No per-case truth/warrant labels, reference functions or hidden graph are used.
"""
from fractions import Fraction as F
from itertools import product
from local_contract import parse,finish
from linear_solve import solve

EDGES={(0,1):0,(0,2):1,(1,2):2}

def regression(values):
    c=[[F(x)for x in row]for row in values]
    if any(c[i][j]!=c[j][i]for i in range(3)for j in range(3)):return None
    bs=[]
    for j in range(3):
        try:v=solve([r[:j]for r in c[:j]],c[j][:j])if j else[]
        except ValueError:return None
        if c[j][j]-sum(x*y for x,y in zip(v,c[j][:j]))!=1:return None
        bs.append(v)
    b=(bs[1][0],bs[2][0],bs[2][1])
    return b if all(x in(-1,0,1)for x in b)else None

def assess(packet):
    p=parse(packet);possible=set(product((-1,0,1),repeat=3));unknown=False
    for r in p['records']:
        if r['received']=='no':continue
        if r['received']=='unknown'or not r['population']:unknown=True;continue
        if r['kind']=='covariance':
            fit=regression(r['values']);possible.intersection_update({fit}if fit is not None else set())
        else:
            v=r['values'];i,j=map(p['order'].index,(v['cause'],v['effect']))
            keep=set()
            for b in possible:
                coeff=b[EDGES[i,j]]if(i,j)in EDGES else 0
                if r['kind']=='natural_total'and(i,j)==(0,2):coeff=b[1]+b[0]*b[2]
                if all(F(v[key])==coeff*F(v[dose])for key,dose in(('mean_low','low'),('mean_high','high'))):keep.add(b)
            possible=keep
    k=EDGES[tuple(map(p['order'].index,p['target']))]
    answers={'yes'if b[k]else'no'for b in possible}
    if not possible:return finish(p,set(),conflict=True)
    # Several compatible models with different answers establish nonidentification,
    # not conflicting reports. An unresolved inventory/receipt stays unresolved.
    if len(answers)>1:answers=set()
    return finish(p,answers,unknown)
