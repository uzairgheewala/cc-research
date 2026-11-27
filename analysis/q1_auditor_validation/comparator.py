"""Same-information ledger; independent calculations, shared bounded byte grammar."""
from .contract import Packet, exact, known, legacy

NAMES={'association':'associated','compatibility':'compatible','support':'supported',
       'application':'applied','attribution':'attribution_supported','retention':'preserved',
       'dependency':'dependent','role':'role_supported','execution':'delivered','structure':'structurally_valid'}


def stop(p,name,reason):
    return p.result(name,None,'inapplicable'if reason in('empty_model_class','incompatible_assumptions')else'unresolved',(reason,))


def topology(vertices, arrows):
    if type(arrows)is not list or any(type(x)is not list or len(x)!=2 or x[0]==x[1]or any(z not in vertices for z in x)for x in arrows):return False
    if len(set(map(tuple,arrows)))!=len(arrows):return False
    remain=set(vertices);edges=set(map(tuple,arrows))
    while remain:
        roots={x for x in remain if not any(b==x and a in remain for a,b in edges)}
        if not roots:return False
        remain-=roots
    return True


def models(p,role):
    rs=[r for r in p.value['references']if r['kind']==role]
    if len(rs)!=1:return None,'reference_unavailable'
    r=rs[0]
    if r['scope']!={'target':p.question['target'],'audience':'local_authorized'}or r['subject_refs']!=[p.subject['domain_id'],p.subject['cutoff_id']]:return None,'reference_scope'
    if r['qualification']=='incompatible_assumptions':return None,'incompatible_assumptions'
    if r['qualification']!='qualified_conditional'or r['coverage']!='complete':return None,r['qualification']
    if not r['assumptions']or len(r['material_refs'])!=1:return None,'reference_argument'
    v,reason=p.read(r['material_refs'][0])
    if reason:return None,reason
    if not exact(v,'domain models definition')or v['definition']!='explicit_finite_class':return None,'reference_definition'
    ns=v['domain'];gs=v['models']
    if type(ns)is not list or not 1<=len(ns)<=4 or any(type(n)is not str for n in ns)or len(set(ns))!=len(ns)or any(t not in ns for t in p.question['target']):return None,'reference_domain'
    if type(gs)is not list or len(gs)>256 or not all(topology(ns,e)for e in gs):return None,'reference_models'
    if not gs:return None,'empty_model_class'
    if len({tuple(sorted(map(tuple,g)))for g in gs})!=len(gs):return None,'duplicate_models'
    return v,None


def output(p):
    v,reason=p.read('output')
    if reason:return None,reason
    if not exact(v,'domain mapping matrix complete absence_qualified role'):return None,'output_grammar'
    ns,mp,mat=v['domain'],v['mapping'],v['matrix']
    if type(ns)is not list or not 1<=len(ns)<=32 or any(type(n)is not str for n in ns)or len(set(ns))!=len(ns):return None,'output_domain'
    if type(mp)is not dict or set(mp)!=set(ns)or any(type(n)is not str for n in mp.values())or len(set(mp.values()))!=len(ns)or any(t not in mp.values()for t in p.question['target']):return None,'variable_mapping'
    if v['role']!=p.subject['output_role']or type(v['complete'])is not bool or type(v['absence_qualified'])is not bool:return None,'output_role'
    if type(mat)is not list or len(mat)!=len(ns)or any(type(r)is not list or len(r)!=len(ns)for r in mat):return None,'output_shape'
    for r in range(len(ns)):
        for c in range(len(ns)):
            x=mat[r][c]
            if x is not None and(type(x)is not int or x not in(0,1,-1)):return None,'output_marks'
            if r==c and x!=0:return None,'output_diagonal'
            if x==-1 and mat[c][r]!=-1:return None,'output_undirected'
    return v,None


def status(m,t):
    count=sum(t in edges for edges in m['models'])
    return 'no'if count==0 else'yes'if count==len(m['models'])else'indeterminate'


def claim(g,t):
    canonical=[g['mapping'][n]for n in g['domain']];c,e=map(canonical.index,t)
    x,y=g['matrix'][e][c],g['matrix'][c][e]
    return 'yes'if(x,y)==(1,0)else'no'if(x,y)==(0,0)and g['complete']and g['absence_qualified']else'unresolved'


def intersection(g,m):
    names=[g['mapping'][n]for n in g['domain']]
    if set(names)!=set(m['domain']):return None
    clauses=[]
    for c in range(len(names)):
        for e in range(len(names)):
            if c==e:continue
            x,y=g['matrix'][e][c],g['matrix'][c][e];edge=[names[c],names[e]]
            if x==1:clauses.append(lambda es,edge=edge:edge in es)
            elif x==-1:clauses.append(lambda es,edge=edge:edge in es or edge[::-1]in es)
            elif x==y==0 and g['complete']and g['absence_qualified']:
                clauses.append(lambda es,edge=edge:edge not in es and edge[::-1]not in es)
    return any(all(c(es)for c in clauses)for es in m['models'])


def observed(p):
    v,err=p.read('events')
    if err:return None,None,err
    if not exact(v,'target events')or v['target']!=p.question['target']or type(v['events'])is not list or len(v['events'])>32:return None,None,'events_grammar'
    seen=set();last=0;ap=None;fin=None
    for row in v['events']:
        if not exact(row,'order occurrence stage value applied')or type(row['order'])is not int or row['order']<1 or type(row['occurrence'])is not str or row['stage']not in('proposal','application','final')or row['value']not in('yes','no','unresolved')or not(row['applied']is None or type(row['applied'])is bool)or(row['stage']!='application'and row['applied']is not None):return None,None,'events_grammar'
        if row['order']<=last or row['occurrence']in seen:return None,None,'event_occurrences'
        last=row['order'];seen.add(row['occurrence'])
        if row['stage']=='application'and type(row['applied'])is bool:ap=row;fin=None
        if row['stage']=='final'and ap is not None:fin=row
    if ap is None:return None,None,'application_unobserved'
    change=None
    if ap['applied']and fin is not None and ap['value']in('yes','no')and fin['value']in('yes','no')and p.closed('events'):change=ap['value']!=fin['value']
    return ap['applied'],change,None


def run(p):
    k=p.question['kind'];name=NAMES[k]
    if k=='association':
        g,err=output(p)
        if err in('source_binding_mismatch','artifact_pin_mismatch','selected_field_mismatch','variable_mapping','output_role'):return known(p,name,False,reasons=(err,))
        if err:return stop(p,name,err)
        return known(p,name,True)
    if k in('compatibility','role','support'):
        g,err=output(p)
        if err:return stop(p,name,err)
        m,err=models(p,'scientific')
        if k!='support'and err:return stop(p,name,err)
        if k=='compatibility':
            ok=intersection(g,m)
            return stop(p,name,'reference_domain')if ok is None else known(p,name,ok)
        answer=claim(g,p.question['target'])
        if k=='role':
            if p.subject['output_role']!='identified_fact'or answer=='unresolved':return known(p,name,True)
            return known(p,name,status(m,p.question['target'])==answer)
        s,se=models(p,'designated_support')
        tr='unresolved'if err or answer=='unresolved'else'agrees'if status(m,p.question['target'])==answer else'disagrees'if status(m,p.question['target'])!='indeterminate'else'unresolved'
        info={'truth':tr,'truth_qualification':err or'qualified_conditional','support_qualification':se or'qualified_conditional'}
        if se:return p.result(name,None,'unresolved',(se,),info)
        if answer=='unresolved':return p.result(name,None,'unresolved',('native_nondefinite',),info)
        st=status(s,p.question['target']);ok=st==answer
        info['support']='warranted'if ok else'not_warranted'if st=='indeterminate'else'contradicted'
        return known(p,name,ok,coverage=info)
    if k=='application':
        x,y,e=observed(p)
        return stop(p,name,e)if e else known(p,name,x,coverage={'overwritten':y})
    if k=='attribution':
        assertion,e=p.read('assertion')
        if e:return stop(p,name,e)
        if not exact(assertion,'predicate value')or type(assertion['value'])is not bool or assertion['predicate']not in('applied','overridden','latent_motive'):return stop(p,name,'assertion_grammar')
        if assertion['predicate']=='latent_motive':return known(p,name,False)
        a,b,e=observed(p);z=a if assertion['predicate']=='applied'else b
        return known(p,name,not e and z is not None and z==assertion['value'])
    if k=='retention':
        m,e=models(p,'scientific')
        if e:return stop(p,name,e)
        t=p.question['target']
        if any(t not in es and t[::-1]not in es for es in m['models']):return p.result(name,None,'inapplicable',('adjacency_not_required',))
        v,e=p.read('carriers')
        if e:return stop(p,name,e)
        if not exact(v,'target carriers')or v['target']!=t or type(v['carriers'])is not list or len(v['carriers'])>8:return stop(p,name,'carrier_grammar')
        names=[];kept=[];open_=[]
        for c in v['carriers']:
            if not exact(c,'id status consumed predicate value')or type(c['id'])is not str or c['status']not in('active','dropped','overridden','proposed')or c['predicate']not in('adjacent','direct')or type(c['value'])is not bool or not(c['consumed']is None or type(c['consumed'])is bool):return stop(p,name,'carrier_grammar')
            names.append(c['id']);kept.append(c['status']=='active'and c['consumed']is True and c['value'])
            open_.append(c['status']in('active','proposed')and c['consumed']is not True)
        if len(set(names))!=len(names):return stop(p,name,'carrier_identity')
        if any(kept):return known(p,name,True)
        if any(open_)or not p.closed('carriers'):return stop(p,name,'carrier_frontier_incomplete')
        return known(p,name,False)
    if k=='dependency':
        v,e=p.read('legacy_dependency')
        if e:return stop(p,name,e)
        from analysis.q1_prospective_audit import assess
        p.kernel_calls+=1;r=assess(v,method='comparator')
        if r['work_state']!='completed':return stop(p,name,','.join(r['reasons']))
        return known(p,name,r['result']['matrix_changed'],coverage={'legacy_result':r['result']})
    if k=='execution':
        v,e=p.read('execution')
        if e:return stop(p,name,e)
        if not exact(v,'state opportunity')or not(v['opportunity']is None or type(v['opportunity'])is bool):return stop(p,name,'execution_grammar')
        if v['state']=='not_run'or v['opportunity']is False:return p.result(name,False,'inapplicable',('no_opportunity',))
        if v['state']=='capture_lost':return p.result(name,False,'supported_finding',('evidence_gap',))
        return known(p,name,True)if v['state']=='returned'else stop(p,name,'execution_unknown')
    if k=='structure':
        g,e=output(p)
        if e:return stop(p,name,e)
        v,e=p.read('structure')
        if e:return stop(p,name,e)
        if not isinstance(v,dict)or v.get('matrix')!=g['matrix']:return stop(p,name,'structure_output_binding')
        r=legacy(p,'AQ5',{'s':v},{'source':'s'},list(g['mapping'].values()),'comparator')
        if r['work_state']!='completed':return stop(p,name,','.join(r['reasons']))
        s=r['result'];ok=not(s['dag_promise_violated']or s['requirements_inconsistent']or s['violated_required']or s['violated_forbidden'])
        return known(p,name,ok,coverage={'legacy_result':s})
    raise ValueError('unknown_kind')


def assess_packet(raw):
    p=Packet(raw)
    try:return run(p)
    except(ValueError,TypeError,KeyError,IndexError,RecursionError)as e:
        return p.result(NAMES[p.question['kind']],None,'unresolved',('payload_unqualified:'+type(e).__name__,))
