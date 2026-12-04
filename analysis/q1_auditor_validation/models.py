"""Candidate finite-class and explicit graph/carrier interpretation; no oracle."""
from .contract import exact


def dag(edges, names):
    if type(edges) is not list or any(type(e)is not list or len(e)!=2 or e[0]==e[1] or any(n not in names for n in e)for e in edges):return False
    if len({tuple(e)for e in edges})!=len(edges):return False
    reached={n:set()for n in names}
    for a,b in edges:reached[a].add(b)
    for k in names:
        for i in names:
            if k in reached[i]:reached[i]|=reached[k]
    return not any(n in reached[n]for n in names)


def reference(p, kind):
    rows=[r for r in p.value['references'] if r['kind']==kind]
    if len(rows)!=1:return None,'reference_unavailable'
    r=rows[0]
    if r['subject_refs']!=[p.subject['domain_id'],p.subject['cutoff_id']] or r['scope']!={'target':p.question['target'],'audience':'local_authorized'}:
        return None,'reference_scope'
    if r['qualification']=='incompatible_assumptions':return None,'incompatible_assumptions'
    if r['qualification']!='qualified_conditional' or r['coverage']!='complete':return None,r['qualification']
    if not r['assumptions'] or len(r['material_refs'])!=1:return None,'reference_argument'
    m,issue=p.read(r['material_refs'][0])
    if issue:return None,issue
    if not exact(m,'domain models definition') or m['definition']!='explicit_finite_class':return None,'reference_definition'
    names=m['domain'];models=m['models']
    if type(names)is not list or not 1<=len(names)<=4 or len(set(names))!=len(names) or any(type(n)is not str for n in names) or not all(n in names for n in p.question['target']):return None,'reference_domain'
    if type(models)is not list or len(models)>256 or not all(dag(e,names) for e in models):return None,'reference_models'
    if not models:return None,'empty_model_class'
    keys=[tuple(sorted(map(tuple,e)))for e in models]
    if len(set(keys))!=len(keys):return None,'duplicate_models'
    return m,None


def graph(p):
    body,issue=p.read('output')
    if issue:return None,issue
    if not exact(body,'domain mapping matrix complete absence_qualified role'):return None,'output_grammar'
    names,mp,g=body['domain'],body['mapping'],body['matrix']
    if type(names)is not list or not 1<=len(names)<=32 or any(type(n)is not str for n in names) or len(set(names))!=len(names):return None,'output_domain'
    if type(mp)is not dict or set(mp)!=set(names) or any(type(v)is not str for v in mp.values())or len(set(mp.values()))!=len(names) or not all(t in mp.values()for t in p.question['target']):return None,'variable_mapping'
    if type(body['complete'])is not bool or type(body['absence_qualified'])is not bool or body['role']!=p.subject['output_role']:return None,'output_role'
    if type(g)is not list or len(g)!=len(names)or any(type(row)is not list or len(row)!=len(names)for row in g):return None,'output_shape'
    for i,row in enumerate(g):
        for j,v in enumerate(row):
            if v is not None and (type(v)is not int or v not in(-1,0,1)):return None,'output_marks'
            if i==j and v!=0:return None,'output_diagonal'
            if v==-1 and g[j][i]!=-1:return None,'output_undirected'
    return body,None


def target_value(g, target):
    inv={v:k for k,v in g['mapping'].items()};a,b=[g['domain'].index(inv[n])for n in target]
    forward,reverse=g['matrix'][b][a],g['matrix'][a][b]
    if (forward,reverse)==(1,0):return 'yes'
    if (forward,reverse)==(0,0)and g['complete']and g['absence_qualified']:return 'no'
    return 'unresolved'


def edge_status(m,target):
    a,b=target;vals=[([a,b]in e)for e in m['models']]
    return 'yes' if all(vals)else'no'if not any(vals)else'indeterminate'


def compatible(g,m):
    if set(g['mapping'].values())!=set(m['domain']):return None
    names=g['domain'];mp=g['mapping'];matrix=g['matrix']
    for model in m['models']:
        edges=set(map(tuple,model));ok=True
        for i,a in enumerate(names):
            for j,b in enumerate(names):
                if i==j:continue
                v=matrix[j][i];back=matrix[i][j];edge=(mp[a],mp[b])
                if v==1 and edge not in edges:ok=False
                if v==-1 and edge not in edges and edge[::-1]not in edges:ok=False
                if v==0 and back==0 and g['complete']and g['absence_qualified']and (edge in edges or edge[::-1]in edges):ok=False
        if ok:return True
    return False
