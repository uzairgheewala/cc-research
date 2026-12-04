"""Candidate rules at the frozen observation contract, not hidden history labels."""
from .contract import Packet, Invalid, exact, known, legacy, encoded
from .models import graph, reference, compatible, target_value, edge_status

PREDICATES={'association':'associated','compatibility':'compatible','support':'supported',
            'application':'applied','attribution':'attribution_supported','retention':'preserved',
            'dependency':'dependent','role':'role_supported','execution':'delivered','structure':'structurally_valid'}


def hold(p,predicate,issue):
    return p.result(predicate,None,'inapplicable' if issue in ('empty_model_class','incompatible_assumptions')else'unresolved',(issue,))


def applications(p):
    body,issue=p.read('events')
    if issue:return None,None,issue
    if not exact(body,'target events')or body['target']!=p.question['target']or type(body['events'])is not list or len(body['events'])>32:return None,None,'events_grammar'
    rows=body['events'];orders=[];occurrences=[]
    for e in rows:
        if not exact(e,'order occurrence stage value applied')or type(e['order'])is not int or e['order']<1 or type(e['occurrence'])is not str or e['stage']not in('proposal','application','final')or e['value']not in('yes','no','unresolved')or not(e['applied']is None or type(e['applied'])is bool)or(e['stage']!='application'and e['applied']is not None):return None,None,'events_grammar'
        orders.append(e['order']);occurrences.append(e['occurrence'])
    if orders!=sorted(set(orders))or len(set(occurrences))!=len(occurrences):return None,None,'event_occurrences'
    applied=[e for e in rows if e['stage']=='application'and type(e['applied'])is bool]
    if not applied:return None,None,'application_unobserved'
    event=applied[-1]
    later=[e for e in rows if e['stage']=='final'and e['order']>event['order']]
    overwritten=None
    if event['applied']and later and event['value']in('yes','no')and later[-1]['value']in('yes','no')and p.closed('events'):
        overwritten=event['value']!=later[-1]['value']
    return event['applied'],overwritten,None


def _run(p, method):
    kind=p.question['kind'];pred=PREDICATES[kind]
    if kind=='association':
        g,issue=graph(p)
        if issue in ('source_binding_mismatch','artifact_pin_mismatch','selected_field_mismatch','variable_mapping','output_role'):
            return known(p,pred,False,reasons=(issue,))
        if issue:return hold(p,pred,issue)
        # Exercise actual AQ1 on an explicit selected object, not an inferred field.
        result=legacy(p,'AQ1',{'s':{'selected_pointer':'/graph','graph':g['matrix']}},
                      {'source':'s','pointer':'/graph','kind':'graph'},g['domain'],method)
        if result['work_state']!='completed':return hold(p,pred,'legacy_selection_held')
        return known(p,pred,result['result']['association']=='matched')
    if kind in ('compatibility','support','role'):
        g,issue=graph(p)
        if issue:return hold(p,pred,issue)
        m,issue=reference(p,'scientific')
        if kind!='support'and issue:return hold(p,pred,issue)
        if kind=='compatibility':
            value=compatible(g,m)
            return hold(p,pred,'reference_domain')if value is None else known(p,pred,value)
        answer=target_value(g,p.question['target'])
        if kind=='role':
            if p.subject['output_role']!='identified_fact':return known(p,pred,True,reasons=('no_identification_promise',))
            if answer=='unresolved':return known(p,pred,True,reasons=('no_definite_direction',))
            status=edge_status(m,p.question['target'])
            return known(p,pred,status==answer)
        w,w_issue=reference(p,'designated_support')
        truth='unresolved'if issue or answer=='unresolved'else'agrees'if edge_status(m,p.question['target'])==answer else'disagrees'if edge_status(m,p.question['target'])!='indeterminate'else'unresolved'
        coverage={'truth':truth,'truth_qualification':issue or 'qualified_conditional','support_qualification':w_issue or 'qualified_conditional'}
        if w_issue:return p.result(pred,None,'unresolved',(w_issue,),coverage)
        if answer=='unresolved':return p.result(pred,None,'unresolved',('native_nondefinite',),coverage)
        status=edge_status(w,p.question['target']);warrant=status==answer
        coverage['support']='warranted'if warrant else'not_warranted'if status=='indeterminate'else'contradicted'
        return known(p,pred,warrant,coverage=coverage)
    if kind=='application':
        applied,overwritten,issue=applications(p)
        return hold(p,pred,issue)if issue else known(p,pred,applied,coverage={'overwritten':overwritten})
    if kind=='attribution':
        assertion,issue=p.read('assertion')
        if issue:return hold(p,pred,issue)
        if not exact(assertion,'predicate value')or type(assertion['value'])is not bool or assertion['predicate']not in('applied','overridden','latent_motive'):return hold(p,pred,'assertion_grammar')
        if assertion['predicate']=='latent_motive':return known(p,pred,False,reasons=('latent_motive_not_identified',))
        applied,overwritten,issue=applications(p)
        observed=applied if assertion['predicate']=='applied'else overwritten
        if issue or observed is None:return known(p,pred,False,reasons=('definite_attribution_not_entailed',))
        return known(p,pred,observed==assertion['value'])
    if kind=='retention':
        m,issue=reference(p,'scientific')
        if issue:return hold(p,pred,issue)
        a,b=p.question['target']
        if not all([a,b]in e or[b,a]in e for e in m['models']):return p.result(pred,None,'inapplicable',('adjacency_not_required',))
        body,issue=p.read('carriers')
        if issue:return hold(p,pred,issue)
        if not exact(body,'target carriers')or body['target']!=p.question['target']or type(body['carriers'])is not list or len(body['carriers'])>8:return hold(p,pred,'carrier_grammar')
        unknown=False;ids=[];preserved=False
        for c in body['carriers']:
            if not exact(c,'id status consumed predicate value')or type(c['id'])is not str or c['status']not in('active','dropped','overridden','proposed')or c['predicate']not in('adjacent','direct')or type(c['value'])is not bool or not(c['consumed']is None or type(c['consumed'])is bool):return hold(p,pred,'carrier_grammar')
            ids.append(c['id'])
            preserved|=c['status']=='active'and c['consumed']is True and c['value']
            unknown|=c['status']in('active','proposed')and c['consumed']is not True
        if len(set(ids))!=len(ids):return hold(p,pred,'carrier_identity')
        if preserved:return known(p,pred,True)
        if unknown or not p.closed('carriers'):return hold(p,pred,'carrier_frontier_incomplete')
        return known(p,pred,False)
    if kind=='dependency':
        body,issue=p.read('legacy_dependency')
        if issue:return hold(p,pred,issue)
        from analysis.q1_prospective_audit import assess
        p.kernel_calls+=1
        import sys
        from analysis.q1_prospective_audit.profiles import native_prune
        prior=sys.getprofile()
        def observe(frame,event,arg):
            if event=='call'and frame.f_code is native_prune.__code__:p.native_evaluations+=1
            if prior:prior(frame,event,arg)
        try:
            if method=='candidate':sys.setprofile(observe)
            out=assess(body,method=method)
        finally:
            if method=='candidate':sys.setprofile(prior)
        if out['work_state']!='completed':return hold(p,pred,','.join(out['reasons']))
        return known(p,pred,out['result']['matrix_changed'],coverage={'legacy_result':out['result']})
    if kind=='execution':
        body,issue=p.read('execution')
        if issue:return hold(p,pred,issue)
        if not exact(body,'state opportunity')or not(body['opportunity']is None or type(body['opportunity'])is bool):return hold(p,pred,'execution_grammar')
        if body['state']=='not_run'or body['opportunity']is False:return p.result(pred,False,'inapplicable',('no_opportunity',))
        if body['state']=='capture_lost':return p.result(pred,False,'supported_finding',('evidence_gap',))
        if body['state']=='returned':return known(p,pred,True)
        return hold(p,pred,'execution_unknown')
    if kind=='structure':
        g,issue=graph(p)
        if issue:return hold(p,pred,issue)
        body,issue=p.read('structure')
        if issue:return hold(p,pred,issue)
        if not isinstance(body,dict)or body.get('matrix')!=g['matrix']:return hold(p,pred,'structure_output_binding')
        out=legacy(p,'AQ5',{'s':body},{'source':'s'},list(g['mapping'].values()),method)
        if out['work_state']!='completed':return hold(p,pred,','.join(out['reasons']))
        value=out['result'];valid=not(value['dag_promise_violated']or value['requirements_inconsistent']or value['violated_required']or value['violated_forbidden'])
        return known(p,pred,valid,coverage={'legacy_result':value})
    raise Invalid('unsupported_kind')


def assess_packet(raw, *, method='candidate'):
    if method=='comparator':
        from .comparator import assess_packet as compare
        return compare(raw)
    if method!='candidate':raise Invalid('method')
    p=Packet(raw)
    try:return _run(p,method)
    except (Invalid,ValueError,TypeError,KeyError,IndexError,RecursionError) as e:
        return p.result(PREDICATES[p.question['kind']],None,'unresolved',('payload_unqualified:'+type(e).__name__,))
