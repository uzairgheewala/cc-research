"""Pure adopted admission arithmetic; actual dispatch uses durable installed ports."""
from decimal import Decimal

SEND_CAP=40
CAP_MICRO=7000000
COVER_MICRO=3000000
INPUT_LIMIT=16384
OUTPUT_LIMIT=4096
SERVED='gpt-6.1-terra-2026-10-26'


def admitted(*,physical,known,unknown,active,held):
    if any(type(v)is not int or v<0 for v in(physical,known,unknown,active)):raise ValueError('accounting_type')
    return not held and not active and not unknown and physical<SEND_CAP and known+COVER_MICRO<=CAP_MICRO


def usage_bill(value):
    if value.get('model')!=SERVED:raise ValueError('served_model_mismatch')
    u=value.get('usage')
    if not isinstance(u,dict):raise ValueError('usage_missing')
    a,b=u.get('prompt_tokens'),u.get('completion_tokens')
    if type(a)is not int or type(b)is not int or a<0 or b<0:raise ValueError('usage_shape')
    if a>INPUT_LIMIT or b>OUTPUT_LIMIT:raise ValueError('usage_breach')
    #2.50/10USD per million including conservative cache-write exposure.
    micro=int((Decimal('2.5')*a+Decimal(10)*b).to_integral_value(rounding='ROUND_CEILING'))
    return {'prompt_tokens':a,'completion_tokens':b,'conservative_cover_microUSD':micro,
            'base_price_estimate_microUSD':a+5*b,'invoice_attested':False}


def pace_ns(start_times,now):
    if type(now)is not int:raise ValueError('monotonic_ns')
    recent=[x for x in start_times if now-x<60000000000]
    return max(0,min(recent)+60000000000-now) if len(recent)>=4 else 0
