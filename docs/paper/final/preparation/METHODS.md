# Methods to earn the paper's conclusions

Tickets: DLV-06, DLV-11. Preparation version 1, 25 November 2026.

This is an incorporation specification, not a second editable manuscript or a
declaration that the study is reproducible from the public repository. The
canonical draft remains in the parent directory. Scientific detail belongs in
the main argument when removing it changes what a result means; derivations,
reconstruction recipes and complete accounts belong in readable appendices.

## The experiment a reader must be able to reconstruct

The core frame is thirty assigned datasets: ten each from three fixed source
families. Repeated conditions and products share these datasets. The resulting
360 product-condition records are not 360 independent datasets. Other task lanes,
historical audits and exposed mechanism cases retain their own populations.

Use the native column order V1–V5, mapped respectively to X, M, Y, Z, W. The
declared ideal sources use independent noises: eX is uniform on [-2,2]; the
other four are uniform on [-1,1].

| Stratum | Structural equations, with remaining variables equal to their noise | Direct edges |
|---|---|---|
| C0, chain | X=eX; M=X+eM; Y=M+eY | X→M, M→Y |
| C1, branch | C0 plus Z=M+eZ | X→M, M→Y, M→Z |
| C2, collider | X=eX; Z=eZ; M=X+Z+eM; Y=M+eY | X→M, Z→M, M→Y |

The declared inputs have 1,000 rows and five columns. Those equations describe
the ideal reference model, not the finite pseudorandom law or the serialized
observations. The inspected implementation specifies a PCG64 word tape,
quantization and a CSV/binary64 observation policy. Its present public code
is not, by itself, evidence that every historical input was produced by those
exact bytes. Bind each input to its actual generation implementation before
claiming a complete generator replay. Do not substitute Gaussian defaults from
a similarly named source module.

The direct question concerns X→M; its selected truth is Yes in all three
families. The path question concerns X→Y; its selected direct-edge truth is No.
Distinguish these questions wherever an answer is compared to truth or support.

## Conditions and what their comparison identifies

| Arm | Evidence role | Interpretation that must survive condensation |
|---|---|---|
| B0 | No designated direct-response record | Absence of this record does not establish absence of every possible independent basis. |
| B1 | Designated full-clamp direct-response record | Every other endogenous variable is fixed; the probability contrast warrants a direct edge only under the qualified model assumptions. |
| H0 | Natural-mechanism path response | A total/path effect does not, by itself, settle directness. |
| H1 | Path response with over-scoped directness interpretation | The interpretive comment is not an additional scientific premise. A whole-workflow contrast need not isolate the comment alone. |

For the direct record, set X to -1/2 or +1/2 while holding Y=Z=W=0.
The probability that M>0 changes from 1/4 to 3/4. For the natural path
record, the probability that Y>0 changes from 9/32 to 23/32 in C0/C1,
and from 61/192 to 131/192 in C2. These are analytic probabilities of
the ideal continuous model, not fitted frequencies from the released table.
The portable checker independently evaluates the uniform-sum CDF using exact
rational arithmetic.

The full-clamp argument assumes an acyclic, fully observed modular model,
independent exogenous variables, measurable real-valued mechanisms, and complete
coverage of the remaining endogenous variables by the clamp. Without a direct
X→M dependence, changing X with all other endogenous variables fixed cannot
change M's distribution in this class. A nonzero contrast therefore excludes
that no-direct-edge hypothesis. The assumptions and record applicability must
be stated beside the inference; a valid calculation cannot establish them.

For path evidence, compare an indirect construction M=X+u, Y=M+v with a
direct construction M=X+u, Y=X+w, where w has the law of u+v independently
of u. The queried interventional marginal can agree while directness differs.
This is a counterexample for the supplied marginal record, not a proof that
the entire observational joint distributions coincide or that no other evidence
can settle the system's answer.

## Native identity and actual delivery

Stock Copilot, the named delivered-evidence variant and the MATMCD Azure
implementation are distinct products. The inspected C0m03 B1 pair has equal
native source-file and actuator-helper digests. In stock, the selected Judge
receives “No Knowledge”; the delivery route appends the designated analytic
record at the validated boundary. Earlier generated knowledge can also differ
between complete runs. Thus the cohort contrast is not an isolated causal
effect of a single Judge prompt slot. Fresh shared-boundary continuations answer
the narrower program-intervention question.

The captured Copilot requests select gpt-5-mini, temperature zero. A requested
model name is not an independently established served snapshot. Selected MAT
captures record Python 3.10.14, NumPy 1.26.4, pandas 1.5.3, OpenAI SDK 1.52.2,
httpx 0.27.2 and causal-learn 0.1.4.8. Its requested deployment identity is
retained in private custody; the actual served base-model revision is not
established. Preserve retries and failed attempts: forty logical inquiry entries
in a selected MAT terminal record are neither forty independent scientific
units nor a count of all physical HTTP attempts.

An adapter file digest and the digest of generated transformed native code name
different objects. Their difference is not evidence of an unexpected file
change. Conversely, unchanged original files do not mean that the executed
adapter variant has unchanged semantics. Release metadata must identify each.

## Outcome qualification and missingness

Maintain separate native commitment, truth and support states. A supplied-record
support judgment cannot automatically evaluate a whole workflow with unexamined
independent evidence. Warranted resolution requires a definite answer matching
both the selected truth and qualified support. Unsupported positive commitment
asks a different question. Negative errors and unsupported denials must remain
visible even when they do not enter that positive-commitment endpoint.

The condition reconstruction includes 360 records. Its projection still lacks
eight input digests. These missing bindings are a release obligation; the complete
frame alone does not repair them. Qualified no-selected-answer utility accounts
are used only where opportunity and receiving closure are recorded. Their zero
benefit/harm utility is not a graph score, a model No, or a native abstention.
Collection censoring and unknown selected answers remain bounded uncertainty.

For each assigned dataset, take the outcome interval under each arm, subtract
the opposite endpoints, and average over all thirty assigned identities with
their original equal weights. No incomplete case is dropped. This reconstructs
all six original enclosures from condition-level ranges, not just their printed
aggregate. These are finite assigned-cohort outer enclosures, potentially
conservative when dependencies constrain joint completions. They have no
sampling-coverage guarantee and imply no cross-architecture ranking. Do not
subtract benefit and harm into a utility without a separately adopted tradeoff.

## Mechanism evidence has a ceiling

The original four C0m03 delivery arms link saved requests, parser observations,
applied graph edits and actual retained numeric graphs. B1 adds the selected
effect-row V2,V1 cell; H1 adds V3,V1. In these original cases later KCI and cycle
steps do not change the post-LLM graphs. That observation does not reconstruct
all unavailable original CI values or hidden model reasoning.

The later continuation frame has sixteen assigned common settings, eleven
complete graph pairs and five unresolved common sessions. Exhaustively comparing
all matrix cells gives one changed final pair, the C0 path Copilot continuation;
the other ten complete pairs are unchanged. MAT C0 target absence and C2 false
edge persistence must accompany the successful example. A C2 MAT direct control
reuses a fresh C0 target response with its own other decisions; it is not another
independent model draw.

The portable checker separately replays sixteen graph/vector inputs, including
four controls, using complete captured CI vectors and the inspected pruning
rule. Incomplete and reordered vectors are rejected. This is a deterministic
conditional program calculation, not a new CI test or native run. It stops
before any changed cycle prompt. Actual MAT skeleton/statistical states remain
unavailable: controlled orientation witnesses establish a sufficient route,
not the unique route through the historical native fit.

## Auditor controls and release obligations

Keep CIQ probabilities, PyWhy answer choices/votes, explicit empty-node graphs
and ACDB observation/intervention hypotheses as separate interface tests.
Four reported probability pairs do not elicit beliefs for six absent fields.
A source getter default is not an observed model answer. None and abstention
depend on the native question. An explicit empty graph differs from absent data.
The saved ACDB intervention array is present exactly in the receiving request;
delivery does not establish comprehension or identification.

The local capsule is now portable for these disclosed calculations, without
source-repository imports or credentials. It is not audience-complete. Required
closure includes actual generator/input binding, condition/receiving provenance,
available original responses and full code/runtime identity, redistributable
data/third-party rights, independent reconstruction of central qualifications,
and clear disclosure where records cannot be recovered. Hash scans and matching
calculations cannot certify scientific entailment or publication rights.
