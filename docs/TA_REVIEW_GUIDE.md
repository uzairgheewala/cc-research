# Review the Q1 report and reproduce its evidence

Tickets: DLV-06, DLV-08, DLV-09, DLV-10, DLV-11.

Start with the [released report](paper/final/releases/final-2026-12-04/report.pdf).
The [release folder](paper/final/releases/final-2026-12-04/README.md) contains the
editable Overleaf ZIP, exact author-supplied inputs, change account and manifest.
The scientific calculation inputs live in [docs/paper/final](paper/final/), not
inside an external paid service. The private research workbench is unnecessary.

## Five-minute route: Python 3.11+, standard library only

Run from this repository root. Git-clone it, or extract the research snapshot
from the combined submission ZIP. No environment file, API key, model download,
Crucis install, native causal learner or original private archive is needed.

```sh
python -I -B tools/check_final_ci.py
python -I -B tools/verify_final_report.py
```

The first command copies the explicit calculation allowlist into a disposable
directory, initializes absent generated TeX, runs the scientific checkers, and
ensures its inputs stayed unchanged. Look for `"status": "passed"`,
`"assigned_datasets": 30` and `"scientific_inputs_unchanged": true`.
The second verifies the PDF/ZIP hashes, every declared source ZIP member,
canonical manuscript correspondence and runtime-metadata display bindings.
Look for `"status": "passed"` and the exact report/source hashes.
It checks recorded build/review bindings; it does not itself compile or read a PDF.

For a durable report-artifact receipt, choose an unused output filename:

```sh
python -I -B tools/verify_final_report.py --out ../report-verification.json
```

## Which result would you like to inspect?

Run the following commands **from `docs/paper/final`**. `check.py --initialize`
is needed only when generated TeX is absent; it rejects existing stale outputs.
`check.py` already calls the subordinate checkers. Individual commands are useful
for inspecting a particular result, not extra requirements after the aggregate passes.

```sh
python -I -B check.py --initialize
python -I -B check.py
```

| Paper question / location | Inspect these inputs | Focused command | What the check establishes |
|---|---|---|---|
| What is the reference and what does a record support? Sections 3-4; A-B | `methods.json`, `numbers.json`, `audit-examples.json` | `python -I -B audit_example_check.py` | Exact stated intervention arithmetic, variable mapping, supplied warrant/admission premises and worked graph decoding; not authentication of those premises. |
| Do the core contrasts survive missing outcomes? Section 4; E | `cohort.json`, `figure-data.json`, `transitions.json` | `python -I -B check.py` | Six unchanged assigned-cohort outer enclosures. They are not population confidence intervals or necessarily sharp joint bounds. |
| Did answers change, or did old guesses gain warrant? Section 4; G | `transitions.json` | `python -I -B transition_check.py` | Paired answer/warrant categories, compatible joint accounting and unresolved pairs over the same assigned tables. |
| Did holding an unsupported edit change the graph? Section 5.1; D,F,J | `audit-examples.json`, `suffixes.json` | `python -I -B audit_example_check.py` | Saved matrix/target relations and bounded action-rule controls. Saved traces, fixed-CI replays and fresh shared-state continuations retain different scopes. |
| What happened in the corrected prompts and PC releases? Section 5.2; M | `diagnostics.json` | `python -I -B diagnostic_check.py` | Recorded two-stage reply tallies, native parse exceptions, no-op checks and separate PC arm outcomes. It does not invent an end-to-end repair joining those separate experiments. |
| Does Unknown beat simple suppression? Section 5.2; O.4-O.6 | `completion-evidence.json`, `boundary_numeric_objects.json`, `boundary-derivation.json` | `python -I -B boundary_check.py` | Ideal-law/reference compatibility derived from numeric objects, plus target constraints, complete saved matrices, sham equality and suppression parity. No new PC fit or provider call. |
| How well did the passive auditor and ledger do? Section 6; O.2 | `completion-evidence.json` | `python -I -B completion_check.py` | Both original 93/96 key-match accounts and the three shared attribution errors. Shared decoders/rules and imperfect references prevent field-accuracy claims. |
| What did the versioned repair establish? O.3 | `qualification-results.json` | `python -I -B qualification_check.py` | Original qualification denominators, reference problems and exposed amendments, not untouched-workflow certification. |
| Which model/settings were used in the final diagnostic? O.5 | `runtime-metadata.json`, `runtime-settings.tex`, `macros.tex` | Root `tools/verify_final_report.py` | Source-bound request/response metadata and linked display; not independently verified hosted weights. |
| What do the external/stress lanes show? Section 4; I | `coverage.json` and `coverage-table.tex` | `python -I -B check.py` | 725 assigned task identities, separated into core/harder/measured/frontier. Counts do not certify completion, reference applicability or external accuracy. |
| What about the older benchmark findings? N | `historical-bridge.json`, `historical-lock-snapshot.json`, `historical-endpoints.json` | `python -I -B check.py` | Frozen numerical readback and the retained endpoint discrepancy; separate from new native execution. See the historical route below for additional available evidence. |

## Expected headline reconstruction

The checker receipts and source objects, rather than a hand-entered table here,
are the numerical authority. Useful sanity checks when navigating them are:

- Thirty assigned core tables; incomplete outcomes retained in the six enclosures.
- Sixteen shared-state settings, eleven completed pairs and five unresolved
  prefixes; a single changed target-pair outcome is not a general repair rate.
- Final B: forty replies, eighty graph endpoints and twenty shams. Unsupported
  constraints change 8/20 to 0/20; four adjacency recoveries coexist with inherited
  errors, and never-forbid matches all ten ternary comparison graphs.
- Original passive-auditor test: 96 views per method across 32 constructed
  episodes, with 93/96 primary-key matches for each method and three shared errors.
  Repeated views are not independent workflows; flawed reference cases remain recorded.

## Historical checkpoint and companion

The [checkpoint archive](paper/q1/releases/checkpoint-2026-11-06/README.md)
is historical. Its source/threshold contract is unchanged. With
`requirements-ci.txt` installed, run from this root:

```sh
python -B tools/check_checkpoint_ci.py
python -B docs/paper/q1/build_numbers.py --check
python -B docs/paper/q1/verify/verify_checkpoint_release.py
```

The [post-submission follow-up](paper/q1/audit/2026-11-06/FOLLOWUP.md)
explains retained stage/endpoint replay prerequisites and remaining gaps.

The separate [companion](https://github.com/uzairgheewala/causal-copilot-q1)
needs NumPy. From its root, run `python run.py reproduce` and `python run.py test`.
`python run.py table` displays recorded output; it is not a replacement for
recomputation. This companion covers its historical original/refinement graph
comparison, not the full report or bootstrap-stage attribution.

## Rebuild or edit the report

The public release includes an Overleaf-ready source ZIP with `report.tex` as
main file, **XeLaTeX**, BibTeX and the course styles. No `output.pdf` is included.
The appendix figures use TikZ. The exact course style selects XCharter, Arial
and Fira Code; supply these fonts and the required TeX packages in a local build.
Do not switch to pdfLaTeX or silently substitute a different course template.

From `docs/paper/final`, with the declared TeX dependencies installed:

```sh
python -B build.py --edition report --output-dir build/review-copy
```

This builds into a new scratch directory and preserves earlier released PDFs.
The source checker rejects stale generated outputs; it does not silently fix
them. The build checks citation/reference convergence and reports layout warnings.
Inspect the PDF after compilation; compiler success alone is not visual approval.
The inactive ICML candidate is a separate development product, not this Q1 release.

## Access limits: what a public reader cannot currently recreate

| Requested operation | Current status | Honest alternative |
|---|---|---|
| Re-authenticate every raw provider exchange | Not supplied as a complete public archive; see `sources.json` access classes | Inspect disclosed projection hashes/metadata and calculate their consequences. A hash does not supply the raw material. |
| Replay every historical native agent call | Requires retained inputs, code/runtime versions, external packages and separately authorized provider access; some historical states were never captured | Use the scoped saved-state/numeric checks. New calls are new observations, not guaranteed historical replicas. |
| Reconstruct unlogged MATMCD PC skeletons/separating sets | Unobserved | Retain the conditional orientation witness; do not substitute a hypothetical history. |
| Recover missing input digests | Eight historical core-condition bindings remain unestablished | Keep them missing; do not borrow another arm's digest. |
| Treat measured-data assignments as a ground-truth accuracy study | References are not uniformly qualified | Retain the outer-lane inventory and withholding; no zero imputation. |
| Claim independent human or universal auditor validation | Not performed/established | Read the finite checks, reference imperfections, shared-model limits and original failures. |

The absence of a full raw replay does not mean it was performed and failed.
Conversely, passing arithmetic is not proof of original collection or scientific truth.

## Common failures

- **Wrong source revision:** use the pins in Crucis's release manifest and fresh
  clones; do not reset your existing modified checkout to silence verification.
- **Missing numbers.tex/bounds.tex:** use `check.py --initialize`, or the root
  disposable-input wrapper. **Stale output:** inspect the difference. Do not use
  `--generate` merely to overwrite evidence of a discrepancy.
- **Receipt already exists:** choose a new `--out` filename; receipts are immutable.
- **Windows long paths:** extract/clone into a short path and use Crucis verifier
  `--scratch-dir` when appropriate. The directory name remains `cc-research` for
  older historical pin checks.
- **Optional software test skipped:** inspect the stated dependency/data reason.
  Skipped means untested under that environment, not passed.
- **TeX font/package error:** use the course's XeLaTeX environment. The short
  scientific reconstruction commands do not require TeX at all.

[AI_USE.md](../AI_USE.md) documents human/AI work, important prompt families,
available excerpts and testing. [RECONSTRUCTION.md](paper/final/RECONSTRUCTION.md)
records the scientific scope. The release manifest binds the exact artifacts;
neither publication nor these checks asserts Gradescope submission.
