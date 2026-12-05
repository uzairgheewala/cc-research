# Q1 final report: source and calculation index

[Read the released PDF](releases/final-2026-12-04/report.pdf) ·
[Overleaf ZIP and release account](releases/final-2026-12-04/README.md) ·
[TA result-by-result guide](../../TA_REVIEW_GUIDE.md).

The course report is the current released edition. The ICML files are a separate
development candidate; shared source updates do not constitute a fresh ICML build
or review. Retain that distinction when using older handoffs below.

From the research root, run `python -I -B tools/check_final_ci.py` and
`python -I -B tools/verify_final_report.py`. In this directory, initialize missing
generated files with `python -I -B check.py --initialize` before read-only checks.


Tickets: DLV-06, DLV-08, DLV-09, DLV-10, DLV-11. Completion revision, 27 November 2026.

`report.tex` is the expanded course report; `icml.tex` is the focused,
anonymous-format ICML2027 candidate. They share scientific definitions, linked
values and references. The course edition provides the longer walkthrough;
the ICML edition selects the central argument. Neither edition's local
preparation constitutes conference submission or publication. The submitted
checkpoint in `../q1/` is unchanged.

Working sources may be newer than the last inspected PDF. `HANDOFF.md` and
`VALIDATION.json` identify exact artifacts, hashes and review/build states;
preserve their version labels. Earlier v4 PDFs remain historical once source
changes until a new build and visual inspection are recorded. Arithmetic,
compilation and internal AI critique do not authenticate every scientific
premise. Outside scrutiny is excluded by the author; none is implied here.

## Reconstruct the disclosed calculations

From this directory or the detached calculation capsule, using Python3.11+:

```sh
python -I -B check.py --initialize  # first checkout: creates only missing generated TeX
python -I -B check.py               # read-only verification
python -I -B completion_check.py
python -I -B qualification_check.py
python -I -B boundary_check.py
```

These commands recompute supplied projections, linked values, assignment frames
and controlled endpoint accounts. They contact no provider, generate no
scientific dataset and fit no causal learner. Their receipts state the realized
scope. See [RECONSTRUCTION.md](RECONSTRUCTION.md) for dependencies and limits.

`python -B check.py --generate` is the author's TeX generation command. Use the
read-only command above to verify existing outputs; do not regenerate files
merely to suppress an unexplained discrepancy.

The earlier cohort and historical audits, program interventions, prospective
pilot and fixed-explanation diagnostic remain different scientific accounts.
The original auditor score and reference problems are preserved. A repaired
procedure and later qualification have separate versions; postoutput reference
adjudication is not a clean retrospective pass. Ledger parity, suppression
parity, useful controls and inherited graph failures are part of the findings.

## Build the correct edition

The course edition requires **XeLaTeX** because its template loads `fontspec`.
The ICML edition uses **pdfLaTeX**. Both require BibTeX. Preserve earlier PDFs
and build in a fresh directory:

```sh
python -B build.py --edition report --output-dir build/new-report
python -B build.py --edition icml --icml-style-zip OFFICIAL_ARCHIVE --output-dir build/new-icml
```

The official archive identity is in `templates.json`. A detached ICML source
ZIP contains its pinned styles and does not need the archive argument. In
Overleaf, select `report.tex` with XeLaTeX or `icml.tex` with pdfLaTeX explicitly.
Each edition's source archive includes its own main file and `.latexmkrc`.

The build freezes explicit inputs, resolves citations/references and checks the
ICML main-text boundary. Compiler success is unreviewed until actual rendered
pages are inspected. Do not describe a stale artifact as the current draft.

## Scientific source map

| Files | Scope |
|---|---|
| `numbers.json`, `sources.json`, `claims.json`, `claim-qualifications.json` | Linked values, portable source identities, claims and their limits. |
| `original-claims.json` | Preserved earlier claims; additions do not silently rewrite the original. |
| `cohort.json`, `coverage.json`, `suffixes.json`, `figure-data.json`, `methods.json` | Original scoped study projections, separate units and observation conditions. |
| `transitions.json`, `transition_check.py` | Original answer/warrant changes and unresolved joint possibilities. |
| `audit-examples.json`, `audit_example_check.py` | Worked research-sidecar calculations under supplied scientific/evidence classes. |
| `diagnostics.json`, `diagnostic_check.py` | Earlier corrected-prompt and separate graph-intervention projections; no invented end-to-end join. |
| `completion-evidence.json`, `completion_check.py` | Closed later auditor/boundary results, original-score accounting and controls. |
| `boundary_numeric_objects.json`, `boundary-derivation.json`, `boundary_check.py` | Full retained numeric graphs/constraints and block premises; conditional model/support/graph derivation without native refits. |
| `registry-contract.json` | Exact adopted registry metadata/value identity; does not authenticate unavailable original sources. |
| `qualification-results.json` and its release-declared checker | Versioned finite qualification and reference adjudication; no field-accuracy guarantee. |
| `historical-bridge.json`, `historical-lock-snapshot.json`, `historical-endpoints.json` | Exact checkpoint aliases/displays and retained endpoint rule, not a new historical authority. |

Source ZIPs contain selected manuscript inputs, projections and checkers, not
the original private archive, full provider traces, protected keys or internal
review packets. Integrity hashes identify bytes; they do not grant distribution
rights or independently validate scientific premises. The exact public/anonymous
access status follows the release manifest and RECONSTRUCTION.md.

AI assistance, important prompt provenance and human responsibility are recorded
in the root `AI_USE.md` and report disclosure. Contexts share model/tool dependence;
agreement is not outside corroboration or an acceptance probability. Local
validation, public release and author submission are separate states.

## First-checkout initialization

Generated `numbers.tex` and `bounds.tex` are deliberately not stored in Git.
`check.py --initialize` derives missing files from the adopted scientific records
and refuses to overwrite any existing discrepancy. Plain `check.py` remains
read-only and fails on missing or stale outputs. The explicit author command
`--generate` is separate; it is not an automatic recovery for a failed check.
This setup change does not revise a number, scientific reference or protocol.
