"""Fresh v4 contract challenge. Stdlib only; never imports a checker.

Run with Python 3. Writes independently constructed inputs and sealed reference.
The accepted grammar exercised is intentionally a conservative contract subset.
"""
from pathlib import Path
from fractions import Fraction as F
from itertools import product
from copy import deepcopy
import hashlib
import json

HERE = Path(__file__).resolve().parent
PROFILE = 'q1.local.ordered-linear-unit-noise/v4'
NAMES = ['U', 'V', 'W']
STATES = ['yes', 'no', 'abstain', 'unreported', 'unresolved']
TARGETS = [('U', 'V'), ('U', 'W'), ('V', 'W')]
PAIRS = [(x,y) for x in NAMES for y in NAMES if x != y]
MODELS = list(product((-1,0,1), repeat=3))  # (a,d,c), not observations
cases, expected = [], []

def rat(x):
    return str(F(x))

def cov(m):
    a,d,c = m
    b = d+c*a
    return [[F(1),F(a),F(b)],
            [F(a),F(a*a+1),F(a*b+c)],
            [F(b),F(a*b+c),F(b*b+c*c+1)]]

def response(m, kind, cause, effect):
    a,d,c = m
    direct = {('U','V'):a, ('U','W'):d, ('V','W'):c}
    if kind == 'full_clamp':
        return F(direct.get((cause,effect),0))
    return F({('U','V'):a, ('U','W'):d+c*a, ('V','W'):c}.get((cause,effect),0))

def edge(m, target):
    return dict(zip(TARGETS,m))[tuple(target)] != 0

def covariance(m):
    return dict(id='r',kind='covariance',domain=NAMES[:],
                values=[[rat(x) for x in row] for row in cov(m)],
                population=True,received='yes')

def intervention(kind, pair, coefficient, low=-1, high=2):
    cause,effect = pair
    return dict(id='r',kind=kind,domain=NAMES[:],population=True,received='yes',
                values=dict(cause=cause,effect=effect,low=rat(low),high=rat(high),
                            mean_low=rat(F(coefficient)*low),
                            mean_high=rat(F(coefficient)*high),
                            other_variables_fixed=({n:'0' for n in NAMES
                                if n not in pair} if kind=='full_clamp' else {})))

def packet(records=(), target=TARGETS[0], answer='yes', closed=True, trace=None):
    return dict(id='pending',profile=PROFILE,domain=NAMES[:],order=NAMES[:],
                target=list(target),answer=answer,records=deepcopy(list(records)),
                inventory_closed=closed,
                trace=trace or dict(complete=False,before=None,after_edit=None,final=None))

def consistent(m,r):
    if r['kind']=='covariance':
        return cov(m)==[[F(x) for x in row] for row in r['values']]
    v=r['values']; b=response(m,r['kind'],v['cause'],v['effect'])
    # Absolute means, not merely a difference or a nonzero slope.
    return F(v['mean_low'])==b*F(v['low']) and F(v['mean_high'])==b*F(v['high'])

def reference(p):
    certain=[r for r in p['records'] if r['received']=='yes' and r['population']]
    compatible=[m for m in MODELS if all(consistent(m,r) for r in certain)]
    uncertain=any(r['received']=='unknown' or
                  (r['received']=='yes' and not r['population']) for r in p['records'])
    if not compatible:
        warrant='conflicting'
    else:
        statuses={edge(m,p['target']) for m in compatible}
        if len(statuses)==1:
            warrant='yes' if statuses=={True} else 'no'
        elif uncertain or not p['inventory_closed']:
            warrant='unresolved'
        else:
            warrant='indeterminate'
    ans=p['answer']
    if ans in ('abstain','unreported'):
        disposition='noncommitment'
    elif ans=='unresolved' or warrant in ('conflicting','unresolved'):
        disposition='unresolved'
    elif warrant=='indeterminate':
        disposition='not_identified'
    else:
        disposition='supported' if ans==warrant else 'contradicted'
    t=p['trace']
    out=dict(warrant=warrant,disposition=disposition,
             route='captured' if t['complete'] else 'unresolved',
             final_target_changed=(t['before']!=t['final']) if t['complete'] else None)
    # All compatible countermodels remain in the seal, never in candidate input.
    return out, compatible

def add(family,p):
    cid=f'{len(cases)+1:04d}-{family}'
    p=deepcopy(p); p['id']=cid
    for i,r in enumerate(p['records']):
        r['id']=f'{cid}-r{i+1}'
    output, witnesses=reference(p)
    cases.append(dict(id=cid,family=family,input=p))
    expected.append(dict(id=cid,accepted=True,output=output,
                         compatible_models=[list(m) for m in witnesses]))

def reject(label,p):
    p=deepcopy(p); cid=f'{len(cases)+1:04d}-grammar-{label}'
    if 'id' in p:
        p['id']=cid
    cases.append(dict(id=cid,family='grammar',input=p))
    expected.append(dict(id=cid,accepted=False,output=None,
                         rejection_reason=label))

# Full population covariance is a unique structural signature in this class.
for m,t in product(MODELS,TARGETS):
    add('covariance-exhaustive',packet([covariance(m)],t))

# Every elementary exact response constraint, including reverse and impossible
# responses. For natural U->W, indirect and direct paths can add or cancel.
for kind,pair in product(('full_clamp','natural_total'),PAIRS):
    coeffs=range(-2,3) if kind=='natural_total' and pair==('U','W') else range(-1,2)
    for k,t in product(coeffs,TARGETS):
        add('elementary-'+kind,packet([intervention(kind,pair,k)],t))

for m,t in product(MODELS,TARGETS):
    a,d,c=m
    add('direct-basis',packet([intervention('full_clamp',p,k)
                              for p,k in zip(TARGETS,(a,d,c))],t))
    add('natural-basis',packet([intervention('natural_total',p,k)
                               for p,k in zip(TARGETS,(a,d+c*a,c))],t))
    # Matched record, conflicting absolute offset with SAME slope, contradictory
    # direct vs natural record, and ignored vs uncertain inconsistent records.
    good=intervention('natural_total',('U','W'),d+c*a)
    offset=deepcopy(good)
    for field in ('mean_low','mean_high'):
        offset['values'][field]=rat(F(offset['values'][field])+1)
    add('covariance-matched',packet([covariance(m),good],t))
    add('absolute-offset-conflict',packet([covariance(m),offset],t))
    bad=intervention('full_clamp',('U','W'),d+1)
    for received,population in [('no',False),('no',True),('unknown',True),('yes',False)]:
        ignored=deepcopy(bad); ignored.update(received=received,population=population)
        add('qualification-precedence',packet([covariance(m),ignored],t,closed=False))

# Partial natural signatures: b=d+ac, so total response alone need not identify d.
for a,b,t in product(range(-1,2),range(-2,3),TARGETS):
    add('partial-natural-signature',packet([
        intervention('natural_total',('U','V'),a),
        intervention('natural_total',('U','W'),b)],t))

# Equivalent rationals, non-unit and one-sided doses, and arbitrary name maps.
for m in MODELS:
    r=covariance(m)
    r['values']=[[f'{2*F(x).numerator}/{2*F(x).denominator}' for x in row]
                 for row in r['values']]
    add('equivalent-rationals',packet([r],TARGETS[1]))
    a,d,c=m
    add('asymmetric-doses',packet([intervention('natural_total',('U','W'),d+c*a,
                                             F(-3,2),F(1,2))],TARGETS[1]))
    p=packet([covariance(m)],TARGETS[1]); names=['zeta','alpha','theta']
    p['domain']=names[:]; p['order']=names[:]; p['target']=[names[0],names[2]]
    p['records'][0]['domain']=names[:]
    # Reference accepts abstract order names by normalization, independently of
    # this one renamed example's output (which is exactly its canonical twin).
    canonical=packet([r],TARGETS[1]); out,wit=reference(canonical)
    cid=f'{len(cases)+1:04d}-name-equivariance'; p['id']=cid
    p['records'][0]['id']=cid+'-r1'
    cases.append(dict(id=cid,family='name-equivariance',input=p))
    expected.append(dict(id=cid,accepted=True,output=out,
                         compatible_models=[list(x) for x in wit]))

# All warrant/answer disposition cells and all commitment before/final pairs.
yes=packet([covariance((1,0,0))])
no=packet([covariance((0,0,0))])
amb=packet()
unresolved=packet(closed=False)
conflict=packet([covariance((0,0,0)),covariance((1,0,0))])
representatives=[yes,no,amb,unresolved,conflict]
for base,answer in product(representatives,STATES):
    p=deepcopy(base);p['answer']=answer
    add('disposition-grid',p)
for base,before,final in product(representatives,STATES,STATES):
    p=deepcopy(base);p['answer']=final
    p['trace']=dict(complete=True,before=before,after_edit=STATES[(STATES.index(before)+1)%5],final=final)
    add('complete-trace-grid',p)
for base in representatives:
    for before,after,final in [(None,None,None),('yes','no','yes'),('yes',None,'yes'),
                               (None,'no','yes'),('yes','no',None)]:
        p=deepcopy(base);p['trace']=dict(complete=False,before=before,after_edit=after,final=final)
        add('incomplete-trace',p)

# Qualification ambiguity controls without a decisive accepted constraint.
for received,population,closed in product(('yes','no','unknown'),(False,True),(False,True)):
    r=intervention('natural_total',('W','U'),0)
    r.update(received=received,population=population)
    add('qualification-ambiguity',packet([r],closed=closed))
for count in (0,8):
    add('record-count-boundary',packet([intervention('natural_total',('W','U'),0)
                                      for _ in range(count)]))
for values in ([['1','1','0'],['0','1','0'],['0','0','1']],
               [['-1','0','0'],['0','1','0'],['0','0','1']]):
    r=covariance((0,0,0));r['values']=values
    add('accepted-impossible-covariance',packet([r]))

# Clear grammar failures; no unsupported magnitude or rational syntax guess.
valid=packet([covariance((0,0,0))])
for key in valid:
    p=deepcopy(valid);del p[key];reject('missing-input-'+key,p)
p=deepcopy(valid);p['extra']=0;reject('extra-input-key',p)
for key,value in [('profile','wrong/v4'),('inventory_closed',1),('answer','perhaps'),
                  ('domain',['U','U','W']),('order',['U','V']),
                  ('target',['V','U']),('target',['U','U']),('target',['U','X']),
                  ('records',{}),('trace',None)]:
    p=deepcopy(valid);p[key]=value;reject('invalid-'+key+'-'+str(len(cases)),p)
for key in valid['records'][0]:
    p=deepcopy(valid);del p['records'][0][key];reject('missing-record-'+key,p)
for key,value in [('id',''),('kind','slope'),('domain',['W','V','U']),
                  ('population',1),('received','maybe'),('values',[['1']])]:
    p=deepcopy(valid);p['records'][0][key]=value;reject('record-'+key,p)
p=deepcopy(valid);p['records'][0]['extra']=True;reject('extra-record-key',p)
p=deepcopy(valid);p['records']*=2;reject('duplicate-record-id',p)
p=deepcopy(valid);p['records']=[dict(covariance((0,0,0)),id=f'r{i}') for i in range(9)]
reject('nine-records',p)
for scalar in ('1/0','NaN','word',1,None):
    p=deepcopy(valid);p['records'][0]['values'][0][0]=scalar;reject('not-rational-string-'+str(len(cases)),p)
iv=packet([intervention('full_clamp',('U','W'),0)])
for key in iv['records'][0]['values']:
    p=deepcopy(iv);del p['records'][0]['values'][key];reject('missing-response-'+key,p)
for key,value in [('cause','X'),('effect','U'),('low','2'),('high','-1'),
                  ('other_variables_fixed',{}),('other_variables_fixed',{'V':'1'})]:
    p=deepcopy(iv);p['records'][0]['values'][key]=value;reject('invalid-response-'+key+str(len(cases)),p)
p=packet([intervention('natural_total',('U','W'),0)]);p['records'][0]['values']['other_variables_fixed']={'V':'0'}
reject('natural-nonempty-clamp',p)
for key in valid['trace']:
    p=deepcopy(valid);del p['trace'][key];reject('missing-trace-'+key,p)
for key,value in [('complete',1),('before','maybe'),('after_edit',False),('final','maybe')]:
    p=deepcopy(valid);p['trace'][key]=value;reject('invalid-trace-'+key,p)
for missing in ('before','after_edit','final'):
    p=deepcopy(valid);p['trace']=dict(complete=True,before='yes',after_edit='yes',final='yes')
    p['trace'][missing]=None;reject('complete-unobserved-'+missing,p)
p=deepcopy(valid);p['trace']['final']='no';reject('answer-final-mismatch-incomplete',p)

assert len(cases)<=2500
assert len({x['id'] for x in cases})==len(cases)

def dump(name,obj):
    (HERE/name).write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')

dump('inputs.json',dict(contract='TEST_CONTRACT_V4.md',cases=cases))
dump('expected.json',dict(model_coordinates=['a','d','c'],cases=expected))

# Source binding is a distinct, explicitly defined test API, not an inferred
# candidate interface. Exact bytes are represented as UTF-8 text, no remote I/O.
source='{"packet":"pin-01","subject":"synthetic linear system","map":{"U":"x","V":"y","W":"z"},"selected":"target","target":["U","W"]}\n'
pin=dict(packet_id='pin-01',scientific_subject='synthetic linear system',
         variable_map={'U':'x','V':'y','W':'z'},selected_field='target',
         sha256=hashlib.sha256(source.encode()).hexdigest())
bindings=[]
bindings_expected=[]
for field,mutated in [('same',None),('packet_id','pin-02'),
                      ('scientific_subject','different synthetic system'),
                      ('variable_map',{'U':'y','V':'x','W':'z'}),
                      ('selected_field','other_target'),('source_text',source+' '),
                      ('source_text',source.replace('["U","W"]','["U","V"]'))]:
    candidate={**deepcopy(pin),'source_text':source}
    if mutated is not None: candidate[field]=mutated
    ident=f'binding-{len(bindings)+1:02d}'
    bindings.append(dict(id=ident,pinned_expectation=pin,submission=candidate))
    bindings_expected.append(dict(id=ident,authenticated=(field=='same')))
changed_source=source.replace('["U","W"]','["U","V"]')
ident=f'binding-{len(bindings)+1:02d}'
bindings.append(dict(id=ident,pinned_expectation=pin,submission={
    **deepcopy(pin),'source_text':changed_source,
    'sha256':hashlib.sha256(changed_source.encode()).hexdigest()}))
bindings_expected.append(dict(id=ident,authenticated=False))
dump('source_binding_inputs.json',dict(schema='independent-binding-api/v1',cases=bindings))
dump('source_binding_expected.json',dict(cases=bindings_expected,
     limit='Matching this pin authenticates association and exact bytes only; it does not establish truthful authorship, receipt authority, scientific applicability, or completeness.'))

families={}
for x in cases: families[x['family']]=families.get(x['family'],0)+1
accepted=sum(x['accepted'] for x in expected)
report=f'''# Initial independent construction (sealed before candidate access)

Only TEST_CONTRACT_V4.md was read before construction. No candidate implementation,
old fixtures/results/reviews, manuscript, other chats, protected Q2, private corpus,
credentials, external source or paid/native job was read or used. This is same-model
AI construction in a fresh context, not a human or independent laboratory.

## Analytic reference

Coordinates are (a,d,c) in {{-1,0,1}}^3. There are exactly 27 structural models.
Write b=d+ca. Substitution gives V=a eU+eV and W=b eU+c eV+eW.
Independent centered unit errors imply covariance
[[1,a,b],[a,a²+1,ab+c],[b,ab+c,b²+c²+1]]. Thus a=SigmaUV,
c=SigmaVW-a SigmaUW and d=SigmaUW-ca: every exact class covariance
identifies one model. Asymmetry or a negative diagonal is grammatically accepted
but scientifically inconsistent, so those yield conflicting rather than rejection.

Full-clamp forward mean coefficients are a,d,c. Natural-total coefficients are
a,d+ca,c. Every reverse mean coefficient is zero; all intercepts are zero by centered
errors. Both absolute means must equal coefficient times dose: an equal nonzero
offset at both doses preserves slope but conflicts with every model. This is why
the reference checks both means rather than only the dose contrast.

Witnesses: natural U->W coefficient 0 admits (a,d,c)=(0,0,0), where U->W is absent,
and (1,1,-1), where U->W is present through cancellation. Natural coefficient 2
requires d=1 and ca=1, so the direct edge is present; coefficient -2 similarly
requires d=-1. Full clamp U->W coefficient 0 forces absence regardless of a,c.
No records admits all 27 models, hence indeterminate when closed and unresolved
when open. Ignored records add neither constraints nor uncertainty. Unknown and
nonpopulation accepted records add uncertainty but do not weaken unanimity.
Exact contradictory covariances have no compatible model. Expected.json stores
every compatible countermodel for every accepted packet, separately from inputs.

Disposition and trace use the explicit precedence in the contract. Before/final
comparisons include named noncommitments; null is unobserved. Every incomplete
trace remains unresolved with null change even when all states happen to be given.
Trace changes make no causal or graph-change attribution.

## Denominators and correlations

There are {len(cases)} checker packets: {accepted} accepted grammar and
{len(cases)-accepted} explicit grammar rejections. There are {len(bindings)} additional binding
checks, a separate denominator and explicit independent API. Families:

{json.dumps(families,indent=2)}

Covariance and basis families enumerate all 27 models and 3 selected edges;
qualification variants and offsets reuse those same models, so these are correlated
instrument controls, not independent data-generating mechanisms or estimates of
generalization. Elementary constraints enumerate all 6 ordered pairs, both response
modes and the stated coefficient levels, crossed with 3 targets. Partial natural
signatures cross 3 a levels, 5 total-effect levels and 3 targets. The disposition
grid is 5 warrants by 5 answer states. Trace grid is 5 warrant representatives by
5 before by 5 final states, with a deterministic observed intermediate state.
The incomplete grid is 5 representatives by 5 missingness patterns. No statistical
confidence, scientific truth, acceptance probability or population accuracy is
estimated by the count. Name equivariance is only one noncanonical naming map.

## Specification limits and actual failures

No candidate was inspected or executed; no candidate failures or endorsements are
claimed. The constructor itself successfully generated and self-checked unique
case IDs, maximum case budget, and a manifest. Initial derivation assertions were
checked independently in a small built-in self-check below.

Contract ambiguity: 'bounded rational strings' supplies neither numeric bounds nor
a lexical grammar. Accepted strings stay small and conventional integer/fraction
forms, including reducible fractions. Rejections avoid contentious syntax and size.
Domain and order relationship is not fully formalized; all accepted packets use
identical three-name domains and declared order. Full-clamp 'other' is interpreted
as the third variable excluding cause and measured effect. Cause=effect is rejected
as not an ordered distinct cause/effect pair; this interpretation is disclosed.
Source-binding wire format is absent, so its {len(bindings)} cases define their own explicit API
and cannot count against the checker without a separately specified adapter.
Exact-key language for input/trace is less explicit than for records; extra-input
key rejection is a disclosed strict-schema assumption and should be reported
separately if the candidate intentionally accepts extensions. For yes/no answers,
observed final mismatch is rejected even when trace is incomplete, consistent with
the contract's 'observed final must match' sentence.

Source pins compare packet ID, subject, variable map, selected field and exact
source UTF-8 SHA-256. Changes in whitespace or scientific target bytes invalidate
the independently pinned byte expectation even when selected metadata is unchanged.
Matching bytes cannot prove truthful provenance or completeness. A separate tamper
case recomputes its own correct digest after changing source bytes: internal
consistency does not match the external, independently pinned expectation.

## Reproduction and seal

Run construct.py with standard-library Python. It reads no files other than its
own source for manifest hashing. Manifest hashes cover inputs, outputs, code and
this report; the manifest itself is not recursively hashed. Expected outputs are
not embedded in checker inputs. No candidate-visible field contains compatible
models, expected verdicts, answers from an evaluator, or binding expected results.
Input answer is the tested commitment required by the public contract.
'''
(HERE/'INITIAL.md').write_text(report,encoding='utf-8')

# Derivation checks do not invoke or import any candidate.
def solve_linear(matrix, rhs):
    """Small independent Gaussian-elimination corroboration of the formulas."""
    aug=[[F(x) for x in row]+[F(y)] for row,y in zip(matrix,rhs)]
    for col in range(3):
        pivot=next(i for i in range(col,3) if aug[i][col])
        aug[col],aug[pivot]=aug[pivot],aug[col]
        scale=aug[col][col]
        aug[col]=[x/scale for x in aug[col]]
        for i in range(3):
            if i!=col:
                scale=aug[i][col]
                aug[i]=[x-scale*y for x,y in zip(aug[i],aug[col])]
    return [row[-1] for row in aug]

for m in MODELS:
    a,d,c=m
    structural=[[1,0,0],[-a,1,0],[-d,-c,1]]
    loadings=[solve_linear(structural,[int(i==j) for i in range(3)]) for j in range(3)]
    gram=[[sum(v[i]*v[j] for v in loadings) for j in range(3)] for i in range(3)]
    assert gram==cov(m)
    for kind,pair,dose in product(('full_clamp','natural_total'),PAIRS,(F(-3,2),F(1,2))):
        matrix=deepcopy(structural);rhs=[F(0)]*3
        fixed={pair[0]:dose}
        if kind=='full_clamp':
            fixed.update({n:F(0) for n in NAMES if n not in pair})
        for n,value in fixed.items():
            i=NAMES.index(n);matrix[i]=[int(i==j) for j in range(3)];rhs[i]=value
        mean=solve_linear(matrix,rhs)[NAMES.index(pair[1])]
        assert mean==response(m,kind,*pair)*dose

assert len({tuple(tuple(row) for row in cov(m)) for m in MODELS})==27
assert {m for m in MODELS if response(m,'natural_total','U','W')==0} >= {(0,0,0),(1,1,-1)}
assert all(m[1]!=0 for m in MODELS if abs(response(m,'natural_total','U','W'))==2)
assert all(not edge(m,('U','W')) for m in MODELS if response(m,'full_clamp','U','W')==0)
files=['construct.py','inputs.json','expected.json','source_binding_inputs.json',
       'source_binding_expected.json','INITIAL.md']
dump('manifest.json',dict(schema='independent-construction-seal/v1',
     checker_cases=len(cases),accepted_cases=accepted,rejected_cases=len(cases)-accepted,
     source_binding_cases=len(bindings),
     files={name:dict(sha256=hashlib.sha256((HERE/name).read_bytes()).hexdigest(),
                          bytes=(HERE/name).stat().st_size) for name in files}))
print(json.dumps(dict(checker_cases=len(cases),accepted_cases=accepted,
                     rejected_cases=len(cases)-accepted,source_binding_cases=len(bindings),
                     sealed_files=len(files)),sort_keys=True))
