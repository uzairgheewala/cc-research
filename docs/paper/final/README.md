# Full Q1 report and ICML candidate

Tickets: DLV-06, DLV-11. Revision 3, 26 November 2026.

`report.tex` is the expanded course edition; `icml.tex` is the condensed,
anonymous-format ICML2027 candidate. They share the scientific argument,
linked values, references and walkthrough appendices. Both incorporate source
models, condition/boundary definitions, record-relative support, unresolved
outcomes, admission logic, native consequences and a separate historical audit.
The revision3 review and build records bind the current candidate. Evidence release, human scientific approval
and conference-readiness gates remain open; neither is submitted or published.
The submitted checkpoint in `../q1/` is unchanged.

## Open the artifacts

The latest local PDFs and source ZIPs are listed in `VALIDATION.json` and
`HANDOFF.md`. Prior builds stay in ignored `build/` directories. Use `report.tex`
as the course main file with **XeLaTeX** in Overleaf; `icml.tex` uses pdfLaTeX.
The course style uses fontspec and cannot compile with pdfLaTeX. Each source ZIP
contains only its edition's main file, required shared source/styles and a local
latexmk default. Verify the Overleaf compiler selection explicitly.

## Reconstruct the disclosed calculations

From this directory with Python3.11 or newer:

```sh
python -B check.py --generate
python -I -B check.py
```

This checks all six finite-cohort enclosures, complete assigned identities,
registry/figure/claim/citation bindings, task and continuation accounts, declared
method parameters, preserved historical displays and the original historical
endpoint point rule. It also recomputes the later48-chain and11-fit diagnostic projections.
No native model, source-repository import or credentials
are required. Successful arithmetic is not original scientific premise validation.

`python -I -B diagnostic_check.py` recomputes the new component panel. A separately
supplied restricted supplement can be checked with
`python -I -B diagnostic_check.py --capsule SUPPLEMENT`. That verifies exact
retained transport bytes and fresh-explanation joins; it does not clear rights
or establish a new outside-human validation. The sourceZIP includes projections
and checkers, not the complete private archive.

If a separately supplied scientific capsule is present under `capsule/`:

```sh
python -I -B capsule/check.py --capsule capsule
```

That separate program also reconstructs condition-level ranges, ideal-model
probabilities, graph/pruning projections and admission observations. The source
ZIP does not contain the private original native archive or an audience-complete
scientific capsule. Original generator/receiving qualification, missing projected
input digests, served-model snapshots and unavailable MAT intermediate states
remain documented limits. `preparation/admission.py` is a reconstruction, not
the study-time implementation or a newly adopted scientific protocol.

## Build

With XeLaTeX, pdfLaTeX and BibTeX on PATH:

```sh
python -B build.py --edition report --output-dir build
python -B build.py --edition icml --icml-style-zip OFFICIAL_ARCHIVE --output-dir build
```

The official archive identity is in `templates.json`; an ICML source ZIP already
contains its pinned styles and does not need that argument. Each build freezes
an explicit input allowlist and fails if those bytes change while it runs.
It creates a fresh directory, resolves bibliography/references and checks the
ICML main-body page boundary. The source ZIP excludes author verdicts, handoffs,
raw reviewer packets and private custody. Compiler success is not visual review;
`VALIDATION.json` records actual inspected artifact identities.

## Evidence and review map

This map describes the repository. Review/workflow documents are intentionally
excluded from the standalone source ZIP, which contains the selected edition,
its scientific projections, compiler inputs and calculation checker.

- `claims.json`, `numbers.json`, `sources.json`: claim/number/source identities and limits.
- `cohort.json`, `coverage.json`, `suffixes.json`, `figure-data.json`: scientific projections, separate unit types and all original bounds.
- `diagnostics.json`, `diagnostic_check.py`, `diagnostic-appendix.tex`: later one-source component observations, full outcomes and portable recomputation.
- `methods.json`: declared source/observation parameters and source identity qualifications.
- `historical-bridge.json`, `historical-lock-snapshot.json`: exact unchanged checkpoint aliases/displays; not a replacement editable registry.
- `historical-endpoints.json`: original-rule and retained endpoint projection, distinct from raw stage reexecution.
- `NUMERICAL_AMENDMENT.md`: reviewed final-only additions; no threshold, population or frozen-contract change.
- `REVIEW.md`, `REVIEW_RESULTS.json`: actual fresh review scope, anchored findings/dispositions and noncalibrated readiness judgments.
- `COMPETITIVENESS.md`: grounded author-side ICML assessment and remaining decisive work.
- `HANDOFF.md`: current release state, commands and continuation pointers.

All raw source-location maps, clean-room packets, reviewer originals and failure
logs remain outside the automatically publishable tree. AI assistance and human
responsibility are disclosed in the paper and the project-root `AI_USE.md`.
