# AI use and human contributions

Tickets: DLV-05, DLV-06, DLV-07. Disclosure prepared 6 November 2026.

This project used AI extensively. ChatGPT/Codex assisted research planning,
software implementation, debugging, literature and evidence checking, manuscript
drafting, and simulated review. Earlier project handoffs also identify Claude
assistance. Exact model versions were not retained for every historical exchange.
AI-produced code and prose were revised through multiple iterations; this was
more than spelling correction or autocomplete.

## Human responsibility

Uzair Gheewala set the research direction, questions, scope and priorities;
approved designs and experimental plans; made scientific and editorial decisions;
challenged proposed framing and interpretations; edited the manuscript in
Overleaf; and selected and submitted the checkpoint. He remains responsible for
the submitted claims and code. These responsibilities do not mean every line was
manually written or independently inspected by a human. This statement does not
attribute authorship or validation to a mentor or to the AI reviewers.

## Substantive assistance and important prompts

The table summarizes important instruction families, including repeated design
and debugging exchanges. Summaries are reconstructions, not verbatim quotations.
Exact excerpts and one labeled editorial cleanup follow the table. The private research
assistance tooling is described by its function; its implementation and unrelated
private records are not needed to reproduce the public analyses.

| Area | Important prompt summary | Resulting work and checks |
|---|---|---|
| Research questions and controls | Identify what a final graph score cannot distinguish; separate data, names, layout, scoring and recorded stages; retain competing explanations and scope limits. | Controlled audit plans and interpretation boundaries. Historical plans, result files and the checkpoint contract retain the actual rules and limits. |
| Instrumentation and analysis | Record system identity, model calls and intermediate outputs without rewriting the original system; score retained graphs; compare paired runs and account for crashes. | Harness and analysis scripts, retained evidence and synthetic regression tests. Full native replay needs separately declared data and execution conditions. |
| Reusable auditing software | Design and implement separate system-connection, experiment, execution, measurement and finding contracts; use concrete examples, bounded work, failure/recovery cases and acceptance gates. | Standalone Crucis code and its own design/test records. This repository holds historical research, not the current framework implementation. |
| Literature and evidence | Read primary work, trace claims to passages, compare the closest overlapping work, and preserve contradictory evidence and access limitations. | Bibliography and `docs/paper/q1/lit_claims.json`, scoped review records and narrower claims. A citation key passing lint is not proof of entailment or a fresh full-text read. |
| Numerical integrity | Bind every printed scientific value to a named source, selector and operation; preserve the frozen numerical contract. | Registry, source hashes and checks covering 78 entries, 13 numerical sources and 19 frozen files. These are evidence readback checks, not independent native reruns. |
| Drafting and presentation | Improve framing, flow, section structure, transitions, citation placement and appendix navigation without expanding the supported claims. | AI-written suggestions and drafts, followed by substantial human revisions and section-by-section dialogue. Actual course LaTeX styles retained. |
| Adversarial and editorial review | Give specialist reviewers bounded investigations and sanitized packets; retain findings, no-finding results, disagreements and adjudications. | Recorded AI reviews, author-exposed rechecks and amendments. Shared models and correlated context limit independence; agreement does not prove truth. |
| Reproduction and delivery | Recompute available recorded results, test isolated installs/archives, inspect the PDF and prepare source-bound submission packages. | Commands and actual outcomes in repository receipts. Missing data, skipped tests and pending public updates remain visible. |

### Important prompt excerpts

The source label identifies the conversation in which the author gave the
instruction. Quoted snippets are verbatim unless marked edited.

| Area | Source | Excerpt |
|---|---|---|
| Research questions and controls | Continue W2 audit protocol | “Walk through rules fixed before exposure, threshold changes after seeing results, permitted amendments, and historical imports with uncertain timing.” |
| Instrumentation and analysis | Continue W2 audit protocol | “including how each output links to its premises, calculation, and comparison scope.” |
| Reusable auditing software | Continue W2 audit protocol | “Let’s choose the first S4 procedures and work through each one’s inputs, formula, when to withhold a result, and what evidence would qualify it.” |
| Literature and evidence | Checkpoint paper and workbench conversation | “Read its primary paper before drawing the distinction from an independent external-system auditor.” |
| Numerical integrity | Audit commit workflow and repo | “Freeze the checkpoint’s scope and evidence contract.” |
| Drafting and presentation | Checkpoint paper and workbench conversation | “Let's do the same short pass for flow and clarity while keeping the scope and linked numbers intact.” |
| Adversarial and editorial review | Audit commit workflow and repo | “build the reviewer system, and use the Crucis paper as the first test case” |
| Reproduction and delivery | Continue W2 audit protocol | “Report each against its expected value. Diagnose any mismatch to the line first.” |
| Milestone validation | Continue W2 audit protocol | “Walk through the held, inconclusive, corrected, and restricted cases end to end, then define each bundle’s acceptance and recovery gates.” |
| Commit workflow | Audit commit workflow and repo | “Local commits should happen automatically going forward.” |

Two additional paper-editing instructions shaped the balance between audit detail
and readable prose:

> “No rewriting or anything just review and assessment doesn't it seem a bit bloated to you?” (edited for spelling and concision)

> “the paper is not just supposed to be like outright writings of the claims”

The paper review retained the internal evidence links and checked which
qualifications needed to appear next to the claim. The excerpts represent the
work families and keep the disclosure focused on this project.

## How AI output was tested and challenged

The code uses synthetic tests, known-answer cases, evidence hashes, explicit
numerical selectors and isolated staged-tree checks. Recorded-result reproduction
is distinguished from rerunning the original model system. Scientific review
explicitly checked cohort and endpoint differences, completion-conditioned stage
comparisons, scoring-rule effects and uncertainty. Valid objections led to
corrections or narrower claims; historical unresolved issues were retained.

For the archived report, the build used XeLaTeX and BibTeX with the actual course
styles. All sixteen rendered pages were inspected, with no unresolved citations
or references and no overfull boxes. The archived-source receipt records the
exact PDF and inputs. Twelve focused checkpoint tests and eight staged-tree gates
passed. The broader repository suite reported 256 tests with 29 skips; those
skips do not establish reproduction of the omitted work.

Six explicit, exact-draft editorial lint dispositions cover grouped paragraph
attribution and structural prose counts. They are visible in the checker output,
invalidated by source edits, and cannot waive unchecked citations or undefined
number keys. Human reading was needed because automated rigor checks had missed
flow, framing and the difference between a ledger and a readable argument.

## Scope and remaining limits

This is a structured summary, consistent with the instructor clarification
supplied by the student that a structured summary including important prompts is
acceptable. It draws on the paper conversation, selected design/implementation
conversations and committed work records. The oldest segment of the W2 chat could not be retrieved in full because the chat tool could not return an oversized turn.
On 6 November, the author confirmed that these cover the important task families
he recalls. That confirmation does not recover missing historical message text.
Some older exact experiment-design/debugging prompts and model versions have not
been recovered; they are not fabricated here. The author should supplement any
important omitted task or instruction before representing the historical prompt
inventory as complete.

Language-model calls made by the causal-discovery systems during experiments are
separate from development assistance. Their identities, costs, requests and
available outputs belong to the experiment records, subject to the documented
access and data restrictions. No new paid campaign was run for this disclosure.

The post-submission audit and source ZIP do not certify universal scientific
correctness, independence of simulated reviewers or whole-paper native replay.
See `docs/paper/q1/POST_SUBMISSION_AUDIT.md` and the archive's review receipts for
the precise remaining checks. The author confirmed submitting the report and combined code ZIP. The
submission record identifies the local artifacts and the level of confirmation.

## Final-report preparation update — 25 November 2026

AI assistance now also covers the first full-Q1 report and shorter conference
candidate, reconstruction of the new assigned-cohort and mechanism evidence,
reference-model derivations, runtime/delivery qualification, a closest-work
comparison and three fresh-context methods-readiness reviews. Three source
preparation agents worked for two turns each with author/source context. They
are not counted as blind manuscript reviewers. Later fresh reviewers received
sanitized, version-bound packets and separately investigated causal/statistical
methods, experimental/software reconstruction, and novelty/combined significance.

The author directed the scope and approved autonomous preparation. AI did not
supply new human scientific approval, native experimental outcomes or a calibrated
acceptance forecast. The reviewers shared a model family and disclosed missing
raw evidence and unavailable served-model versions. Their findings led to a
stronger portable checker, recovery of the actual bounded admission rule,
narrower interpretation requirements and a methods-incorporation plan. Root
software regressions are separate from independent reviewer calibration. The
campaign's call-accounting ambiguity is recorded in its adjudication, rather
than describing every reviewer as uniformly budget-compliant.

Selected pages of **Continue W2 audit protocol** and **Audit commit workflow and
repo** were directly retrieved for this update. This is bounded access to those
two conversations, not recovery of every historical message. The following
additional important excerpts were verified against user messages; snippets are
verbatim, with only the first sentence used for the dossier instruction:

> “Great yes, let’s walk through the complete E1 and E2 examples with the exact information packets, common state, Native boundaries, references and measurements, then close the remaining contract choices and proceed to the bounded build”

> “Great yes, let’s walk through the eight mechanism dossiers with concrete examples, what we can soundly claim in the Q1 paper, what remains unresolved, and exactly how each finding informs what we should build and test in Q2.”

> “Ok great let's prepare a self-contained kickoff prompt for the separate Codex project to extract the generic tools without carrying over private IP, build the reviewer system, and use the Crucis paper as the first test case”

These prompts explain the example-led design, bounded implementation and review
process without exposing private tooling or unrelated records. The final-report
methods package records its exact validation scope. No new native/model campaign
or paid external dispatch was performed for this update. AI model calls made
inside the studied causal-discovery systems remain a separate experimental role.

## Methods-incorporated draft and review update — 25 November2026

The author approved incorporating the methods into both editions and running
fresh scientific/readability review and builds before an ICML assessment. AI
assistance included source-model/support derivations, a versioned historical
registry bridge, bibliography/version checks, manuscript and figure revision,
portable reconstruction code and archive/build inspection. Two author-side
source-preparation turns were separate from seven fresh-context scientific,
software, novelty/synthesis, main-reader, appendix-reader and challenge turns, including a separately budgeted interpretation check.

Important current instruction: “proceed autonomously with incorporating all the
methodological detail and fixes into both drafts, then run the fresh scientific
and readability reviews and builds before giving me a grounded assessment of
ICML competitiveness.”

Reviewers received sanitized draft-bound packets without previous verdicts or
author defenses. Actual findings exposed a packet dependency error, a grammar
mismatch in an independent code reconstruction, stale CI-vector metadata and
closer prior-work overlap. They also identified contrast/unit/branch-label and
appendix-navigation problems. The original failures, no-findings, amendments and
access ceilings were retained. Fresh challenge checked the repaired commands,
admission logic, graph accounts and historical rule; root build/page inspection
is labeled separately. Shared model/corpus/tool correlation and unexposed served
versions remain. This was internal author-side critique, not human independent
validation or an ICML committee review. No acceptance probability was inferred.

No new native/model campaign or paid external dispatch was run for this writing
revision. The checkpoint lock and original six cohort bounds were preserved.
Final human scientific approval, source-rights and audience-complete empirical
reproduction remain explicit obligations. The original AI_USE sections retain
historical task and important-prompt records; this update does not claim a
complete verbatim transcript inventory or undocumented human verification.


## Q1 strengthening design — 25 November 2026

The author asked to distinguish recoverable evidence, new Q1 experiments and
work that would effectively implement Q2, requiring a reasoned case for material
scientific value before spending. AI inspected the existing evidence/claim and
Q2 scope, checked selected primary prior work, verified retention of selected
source pins and independently calculated illustrative sizing bounds. Two fresh
in-app proposal challenges addressed the Q1/Q2/novelty boundary and statistics.
The resulting plan makes the strongest same-information comparison a local gate
before any paid scaling. It is a proposal, not a new study result or a guarantee
of competitiveness; no native/provider experiment, manuscript change or human
outreach occurred. New budgets, data scopes and scientific freezes remain explicit.

## Q1 checker and audience preparation — 25 November 2026

The author asked to “proceed autonomously with the checker fixes and fresh
independent tests, prepare the outside reproduction and human review packets”.
AI implemented new-version receiving, route and source-pin contracts, preserved
older failures and tested exact mathematical controls. A fresh-context constructor
received only a scientific/input specification before generating a sealed
challenge; later code inspection found a shared malformed-covariance parser
failure, which was repaired and retained as exposed regression. A separate
primary-source investigation assessed the surviving contribution. Packet
preparation and a fresh detached reconstruction reader were separate roles;
neutral human first-pass evidence and author comparison material are separated.

Testing includes full output/rejection comparison, affected unit tests, structural
DAG branch tests, detached standard-library execution and repository staged-tree
gates. Counts, actual defects and limits are in analysis/q1_checker_v4/VALIDATION.json
and docs/paper/final/Q1_GAP_INVESTIGATION.md. The contexts share a model and tools;
preparation is not completed human review or independent-laboratory validation.
No new native/provider study, paid dispatch, outreach or public release occurred.
Original cohort/checkpoint numbers and manuscript builds were preserved. Human
scientific judgment, rights/access and any material study budget remain explicit.

## Corrected-prompt review integration — 26 November 2026

Important author instruction: "integrate the supported findings into the Q1
review with exact source bindings, retaining adverse outcomes and earlier
failures/missingness." AI inspected the closed diagnostic and related records,
prepared a neutral all-chain packet and separate scientific/reconstruction
initial and author-comparison stages. It checked source pins and selectors,
clarified D/T versus stronger graph/order premises, preserved mixed and malformed
format outcomes, and assessed the remaining combined-contribution argument.
The reconstruction context accidentally saw one raw chain's author assessment
after deriving counts; that access deviation is preserved. Same-model contexts
and conditional references remain limits; no human validation is asserted.
No new paid/provider/Native execution or Q2 policy work occurred in the paper
review. Manuscript/number/source registries and prior builds were unchanged.

## Both-edition diagnostic integration and review — 26 November 2026

Important author instruction: "proceed autonomously with integrating this into
both drafts, updating the evidence and review packets, then running fresh
scientific and readability reviews and builds."
AI implemented a portable diagnostic projection/checker, final-only number/source
bindings, shared manuscript explanations, all-outcome tables and a figure of
separate observed links. It retained original cohort/checkpoint and study cutoffs.
No new native fit, paid response or Q2 policy implementation occurred here.

Fresh in-app scientific and reconstruction initial contexts examined raw responses,
mathematical assumptions, transport dependencies and scoped calculations. They
caught an actual stage-temperature reporting error, corrected through separate
bindings and rechecked. Reader critique prompted a figure-spacing fix, a D/T
definition and clearer synthesis. Root disclosed another reviewer's finding to
the first reader before sealing; that access deviation remains recorded and
a separate fresh final reader received no verdicts/defenses. Its census-pointer
finding was corrected and checked in a later amendment stage. A proposed
bibliographic correction was declined against pinned primary metadata rather
than accepted merely to satisfy a reviewer.

Validation included thirteen author contract/mutation cases, independent-context
raw reconstruction, both detached sourceZIP builds, all45 PDF pages inspected
with raster-bound reuse after the pointer repair, exact-index gates and preserved
hooks. These checks do not independently validate every original premise,
distribution rights, human scientific review or ICML competitiveness. All review
contexts share model/tool dependence. No acceptance probability was inferred.
The human author sets direction and approves scientific/disclosure decisions;
final human scientific approval remains pending.

## Combined-contribution and presentation challenge — 26 November 2026

Important author instruction: "judge ICML competitiveness again" and
"Challenge the combined contribution and presentation."
AI retrieved current official ICML2027 guidance and selected primary literature,
froze the unchanged draft and a neutral evidence packet, and ran two fresh
in-app initial reviews. One examined the combined scientific increment against
close work; the other sealed a main-only reading before inspecting appendices
and sources. Root sealed its own author-exposed assessment before reviewer
verdicts, then adjudicated findings rather than averaging scores.

The challenge preserved valid scoped findings while distinguishing R's changing
support criterion, missing mechanism state, practical transfer evidence and
presentation needs. A small existing condition-projection check supplied an
unchanged-answer illustration; an initial missing-semantic-record error was
corrected without imputing a native answer. No manuscript/registry/PDF edit,
new native/model study, paid external-model dispatch or Q2 policy work occurred.
Existing compatible build checks were reused; required staged-tree and hook
checks apply to the documentation commit. Public searches were capped and
selected reading was not an exhaustive literature review. Contexts share models,
tools and framing; no human validation or acceptance probability is claimed.

## Q1 refinement planning — 26 November 2026

Important author request: "work out a plan" to refine the drafts and resolve
remaining challenges. AI inspected current instructions, challenge findings,
previous plans and reusable-tool/calibration scope, then prepared a proposed
remaining DAG with bundle outputs, acceptance evidence, ownership, parallel work
and conditional study/release gates. Structural checks cover dependencies,
finding coverage, conditional study authority and unchanged input pins.
No manuscript, registry or PDF changed; no new study or reviewer dispatch ran.
Planning is not execution or scientific acceptance. Existing compatible evidence
checks remain reusable, with actual scope and limits preserved.

## Q1 refinement execution — 26 November 2026

Important author instruction: "Proceed autonomously through the evidence,
drafting, review and build work, then bring me both updated drafts and a
grounded decision on whether we need another Q1 study. And no outside scrutiny
will be taking place."

AI-assisted author tasks reconstructed existing answer/warrant transitions,
built a standard-library worked audit, checked current close primary work and
rewrote the course and condensed drafts. The work clarified designated-record
warrant versus actual component visibility, preserved the original results,
and kept adverse and missing outcomes. New numerical bindings and claim IDs
are final-report amendments, not changes to the submitted checkpoint.

Separate internal reviewers assessed scientific assumptions and statistics,
closest work and the combined contribution, software/evidence reconstruction,
main-first reading and the course/appendix walkthrough. Their initial responses
were sealed before author feedback or other verdicts. Three contexts were new;
two retained only an earlier unrelated synthetic calibration. Role-specific
synthetic defect and sound controls, and a later ambiguity challenge, tested
detection and restraint at those narrow scopes. Shared model/tool dependence
remains; these are author-side AI reviews, not outside scientific validation.

The reviews identified a selected-export manifest failure, diagram overlap,
ambiguous presence/truth wording, a rendered command-glyph problem and an
incorrect template submission notice. Exact findings, failures, amendments and
verification scopes are retained. An initial packet wildcard also included old
workflow files; reviewers reported filename/hash or mechanical-scan access
without reading verdict contents. The replacement uses an explicit input
allowlist. Passing reconstruction does not authenticate every original source
premise or clear evidence-distribution rights. This work adds no native fit,
source draw, paid model dispatch, external review or Q2 policy implementation.

The author chose the research direction, authorized the work and excluded
outside scrutiny. AI critique and successful local builds do not establish
human validation, a general repair method or an ICML acceptance probability.

## Q1 completion, passive-auditor repair and boundary evidence — 27 November 2026

The author approved a bounded local completion path: source consolidation,
passive-auditor/reference repairs, a finite packet-only qualification, redrafting,
internal review and inspected builds. This phase does not authorize new provider
experiments, Native fits, outside scrutiny or Q2 policy development. Earlier
separately authorized A/B execution is a different completed phase.

AI assisted the scientific interpretation of that completed study, explicit
projection/checker preparation, primary-source comparison and reconstruction
documentation. The passive procedure repair distinguishes what a record warrants
from an unknown historical event. Separate contexts constructed a finite panel,
challenged its references before outputs, and later adjudicated observed key
disagreements. Original keys/results remained unchanged. The fresh panel also
exposed ambiguous or missing reference premises; it must not be reported as a
clean pass by replacing its original score after seeing the results. The
postoutput challenger disclosed exposure beyond its intended selected accounts.

The boundary comparison retains its selective-response improvement alongside
the simpler suppression baseline, positive/negative controls, blanket-abstention
losses and inherited graph failures. Private or historical Native scientific
premises are not independently authenticated by portable projection checks.
Some bare Unknown annotations remain disputed; no model mental state is inferred.

Important instruction provenance:

- Direct author approval in this paper chat, recorded in the completion authority:
  “Great, I approve R0–R7. Proceed autonomously through the repairs, qualification,
  redrafting, reviews and builds, making local commits along the way. Then once
  it's all done bring me both updated drafts.”
- The completed study authority records the author’s separate instruction:
  “I approve of all of it including the later A execution and B paid approval”.
  This is an excerpt retained by the study, not an independently recovered full
  transcript of every related chat.
- The assistant-authored design dispatch began: “Prepare one coordinated
  DESIGN-ONLY package for two separate Q1 modules: A, frozen-rule auditor
  validation; B, a narrow fixed-explanation response-contract comparison.”
  It was a preparation specification, later superseded only within the author’s
  separate execution approval. It is not presented as an original human prompt.

The private assistance workbench is described by function: evidence indexing,
versioned claim/review packets, bounded execution accounting and release checks.
Its implementation, private identifiers and unrelated records are excluded.
The author determines direction, scope and scientific/editorial choices and is
responsible for the final content. This does not mean every line was manually
written or independently inspected by a human. No mentor authorship, outside
review, independent-model corroboration or acceptance probability is claimed.

This completion-phase disclosure is finalized against the release’s actual
review/build receipts. A local successful check does not imply original raw
source access, lawful distribution or final author submission. Historical task
families and unavailable exact model versions/prompts remain disclosed above;
this is not a claim of a complete verbatim chat archive.

The completion review used seven fresh internal roles, with separate synthetic
defect/restraint exercises before manuscript access. AI-assisted follow-up
recovered existing numeric reference/constraint/graph objects for detached
derivation, tightened adopted registry-metadata checks, repaired event-read
qualification for latent-motive warrant, and corrected a rendered diagram.
Original test scores and reference-key problems were retained; exposed repairs
were not relabelled fresh validation. Actual tests, review access, failures and
build inspections are bound by the current release records. This work involved
no new scientific dataset, native learner fit, provider response or spending.

## Final repository readiness and publication (4 December 2026)

AI assisted the repository audit, clean-checkout reproduction tests, source and
disclosure integration, documentation and CI repairs, result maps and publication
verification. The author explicitly instructed:

> “proceed onward with all these detailed implementations and publications so
> that the repo is essentially all green and just waiting for the final PDF”

A pristine export revealed that the read-only calculation check expected ignored
generated TeX. Explicit initialization creates missing outputs but rejects
existing discrepancies; adopted scientific records and checkpoint values remain
unchanged. New tests exercise first-run success and non-overwrite failures.
Internal review and exact-commit gates qualify their own scope, not original
provider records or causal truth. The revised Overleaf source/PDF is pending and
must be bound separately. No new paid/native scientific run or submission is
part of this code-release work.

## Final Q1 release closeout

AI assistance integrated the author-supplied final source, bound recorded runtime metadata, repaired presentation/build mismatches without changing outcome records, drafted the TA reproduction route, and verified the PDF/source archive. Both report authors were explicitly authorized; this does not infer code contributions or additional human validation. Checks include portable calculations, release corruption/source-drift tests, a scratch XeLaTeX build and assistant inspection of all rendered pages. The important instruction was: “We need the README to make it super easy for my tA checker to really review and reproduce anything and everything they could ever want to and guide them easily through everything”. No new scientific campaign or paid model requests occurred during closeout.
