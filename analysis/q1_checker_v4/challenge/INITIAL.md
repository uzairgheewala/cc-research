# Initial independent construction (sealed before candidate access)

Only TEST_CONTRACT_V4.md was read before construction. No candidate implementation,
old fixtures/results/reviews, manuscript, other chats, protected Q2, private corpus,
credentials, external source or paid/native job was read or used. This is same-model
AI construction in a fresh context, not a human or independent laboratory.

## Analytic reference

Coordinates are (a,d,c) in {-1,0,1}^3. There are exactly 27 structural models.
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

There are 1226 checker packets: 1160 accepted grammar and
66 explicit grammar rejections. There are 8 additional binding
checks, a separate denominator and explicit independent API. Families:

{
  "covariance-exhaustive": 81,
  "elementary-full_clamp": 54,
  "elementary-natural_total": 60,
  "direct-basis": 81,
  "natural-basis": 81,
  "covariance-matched": 81,
  "absolute-offset-conflict": 81,
  "qualification-precedence": 324,
  "partial-natural-signature": 45,
  "equivalent-rationals": 27,
  "asymmetric-doses": 27,
  "name-equivariance": 27,
  "disposition-grid": 25,
  "complete-trace-grid": 125,
  "incomplete-trace": 25,
  "qualification-ambiguity": 12,
  "record-count-boundary": 2,
  "accepted-impossible-covariance": 2,
  "grammar": 66
}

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
Source-binding wire format is absent, so its 8 cases define their own explicit API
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
