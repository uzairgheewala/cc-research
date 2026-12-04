"""DLV-06/11: complete profile prototype, separate closed-form observation rules."""
from fractions import Fraction as F
from itertools import product
from local_contract import parse,finish

def assess(packet):
    p=parse(packet);candidates=list(product((-1,0,1),repeat=3));unknown=False
    for r in p['records']:
        if r['received']=='no':continue
        if r['received']=='unknown'or not r['population']:unknown=True;continue
        if r['kind']=='covariance':
            c=[[F(x)for x in row]for row in r['values']]
            det=c[0][0]*c[1][1]-c[0][1]**2
            if c[0][0]<=0 or det<=0 or any(c[i][j]!=c[j][i]for i in range(3)for j in range(3)):
                candidates=[];continue
            a=c[0][1]/c[0][0]
            d=(c[0][2]*c[1][1]-c[1][2]*c[0][1])/det
            z=(c[1][2]*c[0][0]-c[0][2]*c[0][1])/det
            if c[0][0]!=1 or c[1][1]-a*c[0][1]!=1 or c[2][2]-d*c[0][2]-z*c[1][2]!=1:
                candidates=[];continue
            candidates=[b for b in candidates if b==(a,d,z)]
        else:
            v=r['values'];i,j=map(p['order'].index,(v['cause'],v['effect']))
            keep=[]
            for b in candidates:
                effect=0
                if(i,j)==(0,1):effect=b[0]
                elif(i,j)==(1,2):effect=b[2]
                elif(i,j)==(0,2):effect=b[1]if r['kind']=='full_clamp'else b[1]+b[0]*b[2]
                if F(v['mean_low'])==effect*F(v['low'])and F(v['mean_high'])==effect*F(v['high']):keep.append(b)
            candidates=keep
    if not candidates:return finish(p,set(),conflict=True)
    edge={(0,1):0,(0,2):1,(1,2):2}[tuple(map(p['order'].index,p['target']))]
    values={b[edge]!=0 for b in candidates}
    answers=({'yes'}if True in values else{'no'})if len(values)==1 else set()
    return finish(p,answers,unknown)
