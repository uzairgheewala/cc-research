"""DLV-06/11: same-record ledger with separate event calculations."""
from .contract import Packet,Invalid,exact,known
from analysis.q1_auditor_validation.comparator import run as original_run, output, claim


def history(p):
    info={'historical_application':'unresolved','historical_override':'unresolved',
          'scope':'selected bound application and same-cutoff final relation; no latent cause'}
    data,error=p.read('events')
    if error:return None,None,error,info
    if not exact(data,'target events')or data['target']!=p.question['target']or type(data['events'])is not list or len(data['events'])>32:
        return None,None,'events_grammar',info
    orders=set();occurrences=set();previous=0;apps=[];finals=[]
    for item in data['events']:
        if (not exact(item,'order occurrence stage value applied')or type(item['order'])is not int or item['order']<1
            or type(item['occurrence'])is not str or not item['occurrence']or item['stage']not in('proposal','application','final')
            or item['value']not in('yes','no','unresolved')or not(item['applied']is None or type(item['applied'])is bool)
            or(item['stage']!='application'and item['applied']is not None)):
            return None,None,'events_grammar',info
        if item['order']<=previous or item['order']in orders or item['occurrence']in occurrences:
            return None,None,'event_occurrences',info
        previous=item['order'];orders.add(previous);occurrences.add(item['occurrence'])
        if item['stage']=='application'and type(item['applied'])is bool:apps.append(item)
        if item['stage']=='final':finals.append(item)
    if not apps:return None,None,'application_unobserved',info
    closed=p.closed('events')
    if len(apps)>1:return None,None,'application_selection_unspecified',info
    selected=apps[-1];applied=selected['applied']
    info.update(historical_application='observed_true'if applied else'observed_false',application_occurrence=selected['occurrence'])
    later=[x for x in finals if x['order']>selected['order']]
    graph,problem=output(p)
    final_relation=None if problem else claim(graph,p.question['target'])
    info['output_qualification']=problem or'available'
    if later and later[-1]['value']in('yes','no')and final_relation in('yes','no'):
        info['endpoint_consistency']='agrees'if final_relation==later[-1]['value']else'conflicting'
    else:info['endpoint_consistency']='unresolved'
    if not applied:return applied,None,'application_not_consumed',info
    if not closed:return applied,None,'events_not_closed',info
    if not later or selected['value']not in('yes','no')or later[-1]['value']not in('yes','no'):
        return applied,None,'final_unobserved',info
    if problem:return applied,None,'endpoint_'+problem,info
    if final_relation not in('yes','no'):return applied,None,'endpoint_unresolved',info
    if info['endpoint_consistency']=='conflicting':return applied,None,'event_output_conflict',info
    changed=selected['value']!=final_relation
    info['historical_override']='observed_true'if changed else'observed_false'
    return applied,changed,None,info


def run(p):
    kind=p.question['kind']
    if kind not in('application','attribution','record_warrant'):return original_run(p)
    if kind=='application':
        value,_,reason,detail=history(p)
        return p.result('applied',None,'unresolved',(reason,),detail)if value is None else known(p,'applied',value,coverage=detail,reasons=('explicit_application_receipt',))
    name='record_warranted'if kind=='record_warrant'else'attribution_supported'
    assertion,error=p.read('assertion')
    if error:return p.result(name,None,'unresolved',(error,))
    if not exact(assertion,'predicate value')or type(assertion['value'])is not bool or assertion['predicate']not in('applied','overridden','latent_motive'):
        return p.result(name,None,'unresolved',('assertion_grammar',))
    if assertion['predicate']=='latent_motive':
        if kind=='record_warrant':
            _,_,read_issue,detail=history(p)
            if read_issue in('artifact_unavailable','restricted','artifact_pin_mismatch','source_binding_mismatch','artifact_grammar','selected_field_mismatch','selected_field_unavailable','events_grammar','event_occurrences'):
                return p.result(name,None,'unresolved',(read_issue,),detail)
        detail={'historical_value':'unresolved','warrant_scope':'visible event record does not identify a private motive'}
        return known(p,name,False,coverage=detail,reasons=('latent_motive_not_entailed',))if kind=='record_warrant'else p.result(name,None,'unresolved',('latent_motive_not_identified',),detail)
    applied,override,reason,detail=history(p)
    value=applied if assertion['predicate']=='applied'else override
    if kind=='attribution':
        return p.result(name,None,'unresolved',(reason or'historical_value_unobserved',),detail)if value is None else known(p,name,value==assertion['value'],coverage=detail)
    if reason in('artifact_unavailable','restricted','artifact_pin_mismatch','source_binding_mismatch','artifact_grammar','selected_field_mismatch','selected_field_unavailable','events_grammar','event_occurrences'):
        return p.result(name,None,'unresolved',(reason,),detail)
    detail['warrant_scope']='entailment by supplied readable observations, not historical truth'
    return known(p,name,value is not None and value==assertion['value'],coverage=detail,
                 reasons=(()if value is not None else('record_does_not_entail_assertion',)))


def assess_packet(raw):
    p=Packet(raw)
    try:result=run(p)
    except(Invalid,ValueError,TypeError,KeyError,IndexError,RecursionError)as error:
        name={'application':'applied','attribution':'attribution_supported','record_warrant':'record_warranted'}.get(p.question['kind'],p.question['kind'])
        result=p.result(name,None,'unresolved',('payload_unqualified:'+type(error).__name__,))
    result['procedure']='q1.audit_episode_procedure/2.2'
    return result
