"""DLV-06/11: campaign fixture grammar, not a new Crucis runtime wire format.

Closed development profile: three named, ordered variables, recursive additive
linear SCM, independent centered unit-variance errors, coefficients {-1,0,1}.
Population moments and exact clamped mean differences are accepted premises.
Neither finite CSV covariance nor unverified natural-language annotations qualify.
"""
from fractions import Fraction as F

PROFILE = 'q1.local.ordered-linear-unit-noise/v4'
KEYS = {'id','profile','domain','order','target','answer','records','inventory_closed','trace'}
FORBIDDEN = {'truth','gold','expected','fault','generating_graph','reference_proof','warrant'}

def parse(p):
    if not isinstance(p,dict):raise ValueError('packet object')
    if set(p)!=KEYS or set(p)&FORBIDDEN: raise ValueError('packet keys')
    if not isinstance(p['id'],str) or not p['id']:raise ValueError('packet identity')
    if p['profile']!=PROFILE: raise ValueError('unqualified profile')
    if not isinstance(p['domain'],list) or not isinstance(p['order'],list) or len(p['order'])!=3 or any(not isinstance(x,str) or not x for x in p['domain']+p['order']):raise ValueError('variable names')
    if len(p['domain'])!=3 or len(set(p['domain']))!=3 or set(p['order'])!=set(p['domain']): raise ValueError('domain/order')
    if not isinstance(p['target'],list) or len(p['target'])!=2 or any(x not in p['domain'] for x in p['target']): raise ValueError('target')
    if p['order'].index(p['target'][0])>=p['order'].index(p['target'][1]): raise ValueError('ordered forward target required')
    if p['answer'] not in ('yes','no','abstain','unreported','unresolved'): raise ValueError('answer')
    if type(p['inventory_closed']) is not bool: raise ValueError('inventory')
    if not isinstance(p['records'],list) or any(not isinstance(r,dict) or not isinstance(r.get('id'),str) or not r['id'] for r in p['records']):raise ValueError('record identity')
    if len(p['records'])>8 or len({r['id'] for r in p['records']})!=len(p['records']):raise ValueError('record identity/budget')
    for r in p['records']:
        if set(r)!={'id','kind','domain','values','population','received'}:raise ValueError('record keys')
        if r['domain']!=p['order']:raise ValueError('evidence domain order')
        if type(r['population']) is not bool or r['received'] not in ('yes','no','unknown'):raise ValueError('evidence status')
        if r['kind'] not in ('covariance','full_clamp','natural_total'):raise ValueError('evidence kind')
        if r['kind']=='covariance':
            if not isinstance(r['values'],list) or len(r['values'])!=3 or any(not isinstance(row,list) or len(row)!=3 for row in r['values']):raise ValueError('covariance matrix arrays required')
            for row in r['values']:
                for n in row: number(n)
        else:
            if set(r['values'])!={'cause','effect','low','high','mean_low','mean_high','other_variables_fixed'}:raise ValueError('response grammar')
            v=r['values']
            if v['cause'] not in p['domain'] or v['effect'] not in p['domain'] or v['cause']==v['effect']:raise ValueError('response target')
            for key in ('low','high','mean_low','mean_high'):number(v[key])
            if number(v['low'])>=number(v['high']):raise ValueError('dose order')
            others=set(p['domain'])-{v['cause'],v['effect']}
            if r['kind']=='full_clamp' and set(v['other_variables_fixed'])!=others:raise ValueError('incomplete clamp')
            if r['kind']=='natural_total' and v['other_variables_fixed']:raise ValueError('total/clamp mismatch')
            if any(number(x)!=0 for x in v['other_variables_fixed'].values()):raise ValueError('only zero clamps qualified')
    if set(p['trace'])!={'complete','before','after_edit','final'} or type(p['trace']['complete'])is not bool:raise ValueError('trace')
    if any(p['trace'][k] not in ('yes','no','abstain','unreported','unresolved',None) for k in ('before','after_edit','final')):raise ValueError('trace states')
    if p['trace']['complete'] and any(p['trace'][k] is None for k in ('before','after_edit','final')):raise ValueError('complete trace requires observed endpoints')
    if p['trace']['final'] is not None and p['answer'] in ('yes','no') and p['trace']['final']!=p['answer']:raise ValueError('inconsistent final subject')
    return p

def number(s):
    if not isinstance(s,str) or len(s)>80:raise ValueError('bounded rational string')
    try:return F(s)
    except (ValueError,ZeroDivisionError):raise ValueError('rational') from None

def finish(p, answers, unknown=False, conflict=False):
    if conflict or len(answers)>1:w='conflicting'
    elif answers:w=next(iter(answers))
    elif unknown or not p['inventory_closed']:w='unresolved'
    else:w='indeterminate'
    a=p['answer']
    disposition=('noncommitment' if a in ('abstain','unreported') else 'unresolved' if a=='unresolved' or w in ('unresolved','conflicting')
        else 'not_identified' if w=='indeterminate' else 'supported' if a==w else 'contradicted')
    return dict(warrant=w,disposition=disposition,route='captured' if p['trace']['complete'] else 'unresolved',
        final_target_changed=(p['trace']['before']!=p['trace']['final']) if p['trace']['complete'] else None)
