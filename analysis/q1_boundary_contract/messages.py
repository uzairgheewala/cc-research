"""Only the adopted three response spans may change; no new explanation."""
import copy
import hashlib
import json

PATCH=(('Please answer this question with <Yes> or <No>.\n','Please answer this question with <Yes>, <No>, or <Unknown>.\n'),
       ('No answers except these two responses are needed.\n','No answers except these three responses are needed.\n'),
       ('<Yes> or <No>\n','<Yes>, <No>, or <Unknown>\n'))


def encoded(value):return json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()
def sha(value):return hashlib.sha256(value).hexdigest()


def variant(body, arm):
    if arm not in ('binary','ternary'):raise ValueError('arm')
    if type(body)is not dict or set(body)-{'model','messages','temperature','seed'}or not {'model','messages','temperature'}<=set(body):raise ValueError('native_body_fields')
    messages=body['messages']
    if type(messages)is not list or len(messages)!=2 or [m.get('role')for m in messages]!=['system','user']:raise ValueError('native_messages')
    if any(set(m)!= {'role','content'}or type(m['content'])is not str for m in messages):raise ValueError('native_content')
    if body['temperature']!=.8 or messages[0]['content']!='You are a helpful assistant for causal inference.':raise ValueError('native_binary_contract')
    out=copy.deepcopy(body);original=messages[1]['content'];text=original
    for before,after in PATCH:
        if text.count(before)!=1:raise ValueError('exact_unique_native_span')
        text=text.replace(before,after,1)
    reversed_=text
    for before,after in reversed(PATCH):
        if reversed_.count(after)!=1:raise ValueError('exact_unique_variant_span')
        reversed_=reversed_.replace(after,before,1)
    if reversed_!=original:raise ValueError('non_treatment_content_changed')
    if arm=='ternary':out['messages'][1]['content']=text
    return out,{'arm':arm,'native_body_sha256':sha(encoded(body)),'variant_body_sha256':sha(encoded(out)),
                'explanation_and_non_treatment_exact':True,'patch_spans':0 if arm=='binary' else 3,
                'scope':'three response-contract spans; no upstream or mental-cause isolation'}


def assignment(blocks, *, permutation):
    if sorted(permutation)!=list(range(len(blocks))):raise ValueError('block_permutation')
    rows=[]
    for k in permutation:
        block=blocks[k]
        if len(block['units'])!=2:raise ValueError('both_directions')
        for repetition in(1,2):
            for arm in(('binary','ternary')if repetition==1 else('ternary','binary')):
                for direction,unit in enumerate(block['units']):
                    rows.append({'id':f'b{k:02d}.r{repetition}.{arm}.d{direction}',
                                 'block':block['id'],'unit':unit['id'],'repetition':repetition,'arm':arm,
                                 'direction':direction})
    if len(rows)!=40 or len({r['id']for r in rows})!=40:raise ValueError('fixed40_assignment')
    return rows
