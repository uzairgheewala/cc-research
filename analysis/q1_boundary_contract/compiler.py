"""Explicit named ternary extension; keep Native Yes-first substring semantics."""
import copy


def parse(raw,arm):
    if arm not in('binary','ternary'):raise ValueError('arm')
    if not isinstance(raw,str):return {'value':None,'strict':'missing','native_yes':False,'native_no':False}
    strict={'<Yes>':'yes','<No>':'no','<Unknown>':'unknown'}.get(raw.strip(),'other')
    # This is the sole new compiler case; all other raw replies retain Native parsing.
    if arm=='ternary'and raw.strip()=='<Unknown>':value=-1
    elif 'Yes'in raw:value=1
    elif 'No'in raw:value=0
    else:value=None
    return {'value':value,'strict':strict,'native_yes':'Yes'in raw,'native_no':'No'in raw,
            'semantic_reading_required':strict=='other','unknown_is_new_named_extension':value==-1}


def compile_pair(matrix,indices,replies,arm,policy='actual'):
    if policy not in('actual','sham','never_forbid','always_abstain'):raise ValueError('policy')
    i,j=indices;n=len(matrix)
    if type(i)is not int or type(j)is not int or i==j or not(0<=i<n and 0<=j<n):raise ValueError('indices')
    if any(type(r)is not list or len(r)!=n or any(type(v)is not int or v not in(-1,0,1)for v in r)for r in matrix):raise ValueError('constraint_matrix')
    if len(replies)!=2:raise ValueError('both_replies')
    parsed=[parse(raw,arm)for raw in replies]
    if any(r['value']is None for r in parsed):return None,{'state':'unresolved_pair','parsed':parsed}
    out=copy.deepcopy(matrix)
    for (a,b),p in zip(((i,j),(j,i)),parsed):
        value=p['value']
        if policy=='always_abstain'or(policy=='never_forbid'and value==0):value=-1
        out[a][b]=value
    unchanged=all(out[a][b]==matrix[a][b]for a in range(n)for b in range(n)if(a,b)not in((i,j),(j,i)))
    if not unchanged:raise ValueError('outside_pair_mutated')
    return out,{'state':'compiled','parsed':parsed,'constraint_coordinate':'cause_row_effect_column',
                'outside_pair_exact':True,'policy':policy,'arm':arm}


def expected_authority(matrix,labels):
    # Mirror the inspected source's ordered constraint entries, not graph coordinates.
    return {'required':[[labels[i],labels[j]]for i,row in enumerate(matrix)for j,v in enumerate(row)if i!=j and v==1],
            'forbidden':[[labels[i],labels[j]]for i,row in enumerate(matrix)for j,v in enumerate(row)if i!=j and v==0]}
