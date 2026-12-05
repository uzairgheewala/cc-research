# Q1 code and evidence guide

Tickets: DLV-06, DLV-08, DLV-09, DLV-10, DLV-11. 4 December 2026.

The submission entry point is [Crucis](https://github.com/crucis-lab/crucis).
This repository owns the manuscript, result records and research calculations.
The [companion](https://github.com/uzairgheewala/causal-copilot-q1) independently
packages one historical retained-graph comparison. It does not reproduce the
whole report. The private research-assistance workbench is not a dependency.

## Read the final report and choose a reproduction route

[Final Q1 PDF](paper/final/releases/final-2026-12-04/report.pdf) ·
[Overleaf source and release receipt](paper/final/releases/final-2026-12-04/README.md) ·
[Full TA walkthrough](TA_REVIEW_GUIDE.md).

## Verify the final calculations without a model call

From a checkout named `cc-research`, with Python 3.11 or newer:

```sh
python -I -B tools/check_final_ci.py
python -I -B tools/verify_final_report.py
```

This standard-library command copies the explicit
[calculation input list](paper/final/calculation-files.json) into a temporary
directory, initializes missing generated TeX, runs the read-only checks and
verifies that source/scientific inputs did not change. Success prints
`"status": "passed"`, `"scientific_inputs_unchanged": true` and the scope.
It needs no API key, native consumer, private path or separately installed Crucis.

For direct inspection in `docs/paper/final`:

```sh
python -I -B check.py --initialize
python -I -B check.py
python -I -B completion_check.py
python -I -B qualification_check.py
python -I -B boundary_check.py
```

`--initialize` creates only absent generated outputs and fails on existing
discrepancies. It never repairs a stale value by overwriting it. `--generate`
remains an explicit author operation, not the verification quickstart.

## What each result family can reproduce

| Result family | Included evidence and command | Supported check / remaining boundary |
|---|---|---|
| Core assigned-cohort comparisons | `cohort.json`, `methods.json`, `check.py` | Exact arithmetic over the assigned frame under supplied references; not original collection or a population confidence interval. |
| Answer versus warrant transitions | `transitions.json`, `transition_check.py` | Condition-level labels and compatible joint accounting; source qualification remains a premise. |
| Saved traces and shared-state holds | `audit-examples.json`, `suffixes.json`, `audit_example_check.py`, `check.py` | Disclosed native meanings and recorded endpoint matrices; saved replays are separate from fresh continuations and missing histories remain missing. |
| Corrected prompt and separate PC releases | `diagnostics.json`, `diagnostic_check.py` | Returned-answer counts, parse flags and separate graph-arm results; no unobserved end-to-end repair. |
| Passive-auditor tests and repair | `completion-evidence.json`, `qualification-results.json`, their checkers | Original key agreement, reference limitations and exposed amendments; no field accuracy or unseen-workflow certification. |
| Fixed-explanation Unknown comparison | `boundary_numeric_objects.json`, `boundary_check.py`, `completion_check.py` | Reference compatibility, complete disclosed graph/constraint objects, shams and suppression parity; no new PC fit or provider response. |
| Historical checkpoint findings | [Checkpoint guide](paper/q1/audit/2026-11-06/FOLLOWUP.md) | Frozen readback and separately scoped retained-evidence replays; excluded original files are not silently supplied. |
| Companion original/refinement comparison | Companion `python run.py reproduce` and `python run.py test` | Retained reduced numeric graphs and references; not the entire paper or bootstrap-stage attribution. |

Scientific interpretation remains distinct from calculation success. The final report retains the
cohort sign/attribution qualifications; this release does not tighten the adopted
intervals or change the study reference contract.
Known noncommitment, missing replies, empty graphs and unqualified references
remain different states. Repeated branches/views do not enlarge the table count.

## Environment and access

Portable final calculations use Python 3.11+ and the standard library. Broader
research CI uses `requirements-ci.txt`. The companion requires NumPy as declared
in its `requirements.txt`. Native/framework dependencies and optional classical
learner versions belong to Crucis's `pyproject.toml` and scoped runtime records.
Selected served-model versions and complete historical producer/receiver
closure are unavailable; do not infer them from a deployment label.

Raw native runs, provider requests/responses, original intermediate archives,
some input digests and separately qualified supplements are not all included.
Their hashes establish identities, not access, scientific validity or rights.
The default route recomputes disclosed projections. Any command requiring an
excluded input must report that prerequisite rather than substitute zeros,
empty outputs or a new scientific baseline. No paid rerun is needed for the
default route, and none is launched implicitly.

See [RECONSTRUCTION.md](paper/final/RECONSTRUCTION.md) for detailed boundaries.
Preserve applicable third-party notices and data terms. This research tree does
not inherit the framework's Apache license by association. A new license or raw
evidence redistribution requires its own decision.

## Final report state

The [release](paper/final/releases/final-2026-12-04/README.md) binds the exact
supplied originals, integrated editable source, rebuilt PDF and build/visual
review records. `tools/verify_final_report.py` checks those byte bindings and
their correspondence to canonical source without TeX. The immutable code
snapshot containing `docs/Q1_REPORT_RELEASE.json` establishes the release version.
Earlier v5 builds and the submitted checkpoint remain historical. ICML is a
separate candidate and is not certified by this report release.

Human/AI contributions and important prompt families are in [AI_USE.md](../AI_USE.md).
Internal reviews are not outside human scrutiny or proof of acceptance.
