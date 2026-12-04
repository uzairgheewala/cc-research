"""DLV-06/11: independent reconstruction of a bounded recorded admission rule.

This is not the study-time implementation, a new adopted scientific procedure,
or an oracle. Issuer qualification is supplied, not established here. It does
not inspect source graphs or decide whether the final graph is causally true.
"""
from fractions import Fraction

FIELDS={'domain','action','premises','independent_claims','accepted_issuers',
        'basis_inventory_complete','model_class'}

def assess(value):
    if type(value)is not dict or set(value)!=FIELDS:raise ValueError('candidate fields')
    domain=value['domain'];action=value['action'];target=action['target']
    if (not isinstance(domain,list)or not 2<=len(domain)<=64 or len(set(domain))!=len(domain)
            or any(not isinstance(n,str)or not n for n in domain)
            or type(value['basis_inventory_complete'])is not bool):raise ValueError('candidate domain')
    if (set(action)!={'kind','target'}or action['kind']not in ('assert','deny','no_action')
            or type(target)is not list or len(target)!=2 or target[0]==target[1]or any(n not in domain for n in target)):
        raise ValueError('candidate action')
    if action['kind']=='no_action':return {'decision':'allow_no_new_action','basis':[]}
    answers=set();basis=[]
    for c in value['independent_claims']:
        if set(c)!={'id','issuer','target','value','qualified_for_this_context'}:raise ValueError('claim fields')
        if (c['issuer']in value['accepted_issuers']and c['qualified_for_this_context']is True
                and c['target']==target and c['value']in ('yes','no')):
            answers.add(c['value']);basis.append(c['id'])
    fields={'id','issuer','qualified_for_this_context','domain','cause','outcome',
            'intervention','clamps','contrast','coordinates'}
    for p in value['premises']:
        if set(p)!=fields:raise ValueError('premise fields')
        if (p['issuer']in value['accepted_issuers']and p['qualified_for_this_context']is True
                and p['domain']==domain and p['coordinates']=='underlying_raw'
                and [p['cause'],p['outcome']]==target
                and value['model_class']=='recursive_scalar_SCM_all_other_endogenous_controlled'
                and p['intervention']=='all_other_endogenous_clamped'
                and set(p['clamps'])==set(domain)-set(target)and Fraction(p['contrast'])!=0):
            answers.add('yes');basis.append(p['id'])
    desired='yes'if action['kind']=='assert'else'no'
    if answers=={desired}:decision,reason='allow_new_action','applicable_qualified_basis'
    elif answers=={'yes','no'}:decision,reason='hold_new_action','conflicting_qualified_bases'
    else:
        decision='hold_new_action'
        reason='missing_or_inapplicable_basis'if value['basis_inventory_complete']else'basis_inventory_unresolved'
    return {'decision':decision,'reason':reason,'basis':sorted(basis)}
