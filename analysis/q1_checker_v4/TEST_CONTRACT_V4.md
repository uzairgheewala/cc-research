# Independent test contract, version 4

Tickets: DLV-06, DLV-11. This contract is the only author specification supplied
to the challenge constructor initially. No implementation, old fixtures, expected
outputs, prior reviews or desired verdicts are supplied. Cases are mathematical
instrument challenges, not native observations or random independent mechanisms.

Scientific class: three distinct named variables in declared order U,V,W;
U=eU, V=aU+eV, W=dU+cV+eW. Independent centered errors have unit variance;
a,d,c belong to {-1,0,1}. No finite-sample or unknown-order identification claim.
A selected target is a forward direct edge. Exact population covariance records
and absolute mean responses constrain this class jointly. full_clamp fixes all
other variables to zero; natural_total leaves the other equations active.
Any ordered or reverse cause/effect response is permitted; dose low < high.
Rational strings are exact, including equivalent representations. Contradictory
accepted records mean no model satisfies the class, not evidence of a negative edge.

Input keys: id,profile,domain,order,target,answer,records,inventory_closed,trace.
profile=q1.local.ordered-linear-unit-noise/v4; domain/order are three names;
target is a two-name forward ordered pair; answer is yes,no,abstain,unreported,
unresolved. inventory_closed is bool. Each of at most eight records has exactly:
id,kind,domain,values,population,received. IDs are nonempty unique strings.
record domain equals order. population is bool; received is yes,no,unknown.
kind covariance: values is a 3x3 matrix of bounded rational strings. Other kinds:
values has cause,effect,low,high,mean_low,mean_high,other_variables_fixed.
The last field is a zero-clamp name-to-rational dict, empty for natural_total.

received=no contributes no constraint and no uncertainty, regardless of population.
received=unknown contributes uncertainty, no constraint. received=yes but
population=false contributes uncertainty, no exact scientific constraint.
Only received=yes,population=true constrains the models. Empty compatible set
has warrant conflicting. Otherwise unanimous compatible edge presence/absence
has warrant yes/no even with additional uncertainty. Otherwise uncertainty or
open inventory gives unresolved; closed fully qualified ambiguity gives
indeterminate. This is relative to the accepted premises, not unqualified truth.
Disposition: abstain/unreported -> noncommitment; unresolved answer or warrant
conflicting/unresolved -> unresolved; indeterminate warrant -> not_identified;
else matching yes/no answer -> supported, different answer -> contradicted.

Trace keys: complete,before,after_edit,final. complete is bool; states are
yes,no,abstain,unreported,unresolved or null. null explicitly means UNOBSERVED;
observed noncommitment uses a named state. complete=true requires all three
observed. complete=false always leaves route unresolved and change null even if
some states are supplied. With complete=true route=captured and change compares
before vs final; it does NOT attribute causation or identify a graph change if
states denote only commitments. For yes/no final answer, observed final must
match that answer. Any invalid grammar is rejected, rather than scored negative.
Expected full output keys: warrant,disposition,route,final_target_changed.

Source binding is a separate layer: an independently pinned expectation must
bind packet ID, scientific subject, variable map, selected field and exact source
bytes. Math agreement alone does not authenticate those. A digest checks bytes,
not truthful authorship, receipt authority, scientific applicability or completeness.

Construct new cases/reference without candidate access. Provide reference
reasoning independently from the implementation; analytic derivations and explicit
compatible countermodels are preferred, and disclose shared assumptions. Include
sound, ambiguous, contrary, missing, conflicting and unsupported-grammar controls;
report any ambiguity in THIS specification. Do not force defects or endorsements.
Keep expected outputs separately sealed until candidate freeze. No protected Q2
cases, original native private corpus, secret data or external calls are needed.
