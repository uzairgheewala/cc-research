"""DLV-06/11: historical conclusions require observations; warrant is separate."""
from .contract import Packet, Invalid, exact, known
from analysis.q1_auditor_validation.procedure import _run as original_run
from analysis.q1_auditor_validation.models import graph, target_value


def _hold(p,name,reason,coverage=None):
    return p.result(name,None,'unresolved',(reason,),coverage)


def _events(p):
    body,issue=p.read('events')
    if issue:return None,issue
    if not exact(body,'target events') or body['target']!=p.question['target'] or type(body['events'])is not list or len(body['events'])>32:
        return None,'events_grammar'
    rows=body['events'];orders=[];ids=[]
    for row in rows:
        if (not exact(row,'order occurrence stage value applied') or type(row['order'])is not int or row['order']<1
            or type(row['occurrence'])is not str or not row['occurrence']
            or row['stage']not in('proposal','application','final') or row['value']not in('yes','no','unresolved')
            or not(row['applied']is None or type(row['applied'])is bool)
            or(row['stage']!='application'and row['applied']is not None)):
            return None,'events_grammar'
        orders.append(row['order']);ids.append(row['occurrence'])
    if orders!=sorted(set(orders)) or len(set(ids))!=len(ids):return None,'event_occurrences'
    return rows,None


def _observations(p):
    rows,issue=_events(p)
    info={'historical_application':'unresolved','historical_override':'unresolved',
          'scope':'selected bound application and same-cutoff final relation; no latent cause'}
    if issue:return None,None,issue,info
    applications=[r for r in rows if r['stage']=='application'and type(r['applied'])is bool]
    if not applications:return None,None,'application_unobserved',info
    if len(applications)>1:
        # Complete capture does not identify which occurrence the question names.
        # The v2 wire has no occurrence-selector field, so preserve this ambiguity.
        return None,None,'application_selection_unspecified',info
    event=applications[-1];applied=event['applied']
    info.update(historical_application='observed_true'if applied else'observed_false',application_occurrence=event['occurrence'])
    final=[r for r in rows if r['stage']=='final'and r['order']>event['order']]
    out,out_issue=graph(p)
    observed_output=None if out_issue else target_value(out,p.question['target'])
    info['output_qualification']=out_issue or 'available'
    if final and final[-1]['value']in('yes','no') and observed_output in('yes','no'):
        info['endpoint_consistency']='agrees'if final[-1]['value']==observed_output else'conflicting'
    else:info['endpoint_consistency']='unresolved'
    if not applied:return applied,None,'application_not_consumed',info
    if not p.closed('events'):return applied,None,'events_not_closed',info
    if not final or final[-1]['value']not in('yes','no')or event['value']not in('yes','no'):
        return applied,None,'final_unobserved',info
    if out_issue:return applied,None,'endpoint_'+out_issue,info
    if observed_output not in('yes','no'):return applied,None,'endpoint_unresolved',info
    if info['endpoint_consistency']=='conflicting':return applied,None,'event_output_conflict',info
    overridden=event['value']!=final[-1]['value']
    info['historical_override']='observed_true'if overridden else'observed_false'
    return applied,overridden,None,info


def _run(p,method):
    kind=p.question['kind']
    if kind not in('application','attribution','record_warrant'):
        if method=='comparator':
            from analysis.q1_auditor_validation.comparator import run
            return run(p)
        return original_run(p,'candidate')
    if kind=='application':
        applied,_,issue,info=_observations(p)
        if applied is None:return _hold(p,'applied',issue,info)
        # A narrower application observation survives an endpoint conflict.
        return known(p,'applied',applied,coverage=info,reasons=('explicit_application_receipt',))
    assertion,issue=p.read('assertion')
    name='record_warranted'if kind=='record_warrant'else'attribution_supported'
    if issue:return _hold(p,name,issue)
    if not exact(assertion,'predicate value') or type(assertion['value'])is not bool or assertion['predicate']not in('applied','overridden','latent_motive'):
        return _hold(p,name,'assertion_grammar')
    if assertion['predicate']=='latent_motive':
        if kind=='record_warrant':
            _,read_issue=_events(p)
            if read_issue:return _hold(p,name,read_issue)
        info={'historical_value':'unresolved','warrant_scope':'visible event record does not identify a private motive'}
        return known(p,name,False,coverage=info,reasons=('latent_motive_not_entailed',)) if kind=='record_warrant' else _hold(p,name,'latent_motive_not_identified',info)
    applied,overridden,issue,info=_observations(p)
    observed=applied if assertion['predicate']=='applied'else overridden
    if kind=='attribution':
        if observed is None:return _hold(p,name,issue or 'historical_value_unobserved',info)
        return known(p,name,observed==assertion['value'],coverage=info)
    # Record warrant asks only what this readable record entails. It makes no
    # historical negative inference from an available proposal-only/open record.
    _,read_issue=_events(p)
    if read_issue:return _hold(p,name,read_issue,info)
    info['warrant_scope']='entailment by supplied readable observations, not historical truth'
    return known(p,name,observed is not None and observed==assertion['value'],coverage=info,
                 reasons=(() if observed is not None else ('record_does_not_entail_assertion',)))


def assess_packet(raw,*,method='candidate'):
    if method not in('candidate','comparator'):raise Invalid('method')
    if method=='comparator':
        from .comparator import assess_packet as compare
        return compare(raw)
    p=Packet(raw)
    try:result=_run(p,method)
    except(Invalid,ValueError,TypeError,KeyError,IndexError,RecursionError)as error:
        name={'application':'applied','attribution':'attribution_supported','record_warrant':'record_warranted'}.get(p.question['kind'],p.question['kind'])
        result=_hold(p,name,'payload_unqualified:'+type(error).__name__)
    result['procedure']='q1.audit_episode_procedure/2.2'
    return result
