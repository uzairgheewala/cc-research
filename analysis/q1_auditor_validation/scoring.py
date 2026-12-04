"""Frozen finite-frame comparison; not a field accuracy estimator."""
from collections import Counter


def primary(account):
    rows=account.get('results',[])
    if len(rows)!=1:raise ValueError('one_primary_required')
    r=rows[0];v=r['proposition']
    return {'state':r['state'],'predicate':v['predicate'],'value':v['value'],'strength':r['strength']}


def compare(actual, expected):
    if not isinstance(expected.get('allowed'),list)or not expected['allowed']:
        return {'state':'unscorable','matched':None,'eligibility':expected.get('eligibility','reference_unresolved')}
    try:
        value=primary(actual)
    except(ValueError,KeyError,TypeError):
        return {'state':'instrument_failed','matched':False,'eligibility':expected.get('eligibility')}
    return {'state':'scored','matched':value in expected['allowed'],'actual':value,
            'allowed':expected['allowed'],'eligibility':expected.get('eligibility','reference_unresolved')}


def enclosure(values):
    if any(v not in(True,False,None)for v in values):raise ValueError('binary_or_unknown')
    return {'assigned':len(values),'lower':sum(v is True for v in values),
            'upper':sum(v is not False for v in values),'meaning':'finite_count_enclosure_not_CI'}


def summarize(rows):
    out={'assigned':len(rows),'by_method':{},'scope':'finite purposive frame; repeated views and methods are dependent'}
    for method in sorted({r['method']for r in rows}):
        rs=[r for r in rows if r['method']==method]
        out['by_method'][method]={'assigned':len(rs),'states':dict(Counter(r['comparison']['state']for r in rs)),
            'conformance':enclosure([r['comparison']['matched']for r in rs]),
            'by_regime':{}}
        for family in sorted({r['family']for r in rs}):
            xs=[r for r in rs if r['family']==family]
            out['by_method'][method]['by_regime'][family]={'assigned':len(xs),
                'conformance':enclosure([r['comparison']['matched']for r in xs]),
                'eligibility':dict(Counter(r['comparison'].get('eligibility')for r in xs))}
    return out
