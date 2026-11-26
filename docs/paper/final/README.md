# Full Q1 report and ICML candidate

Tickets: DLV-06, DLV-11. Editorial cutoff: 25 November 2026.

`report.tex` is the full course edition. `icml.tex` is a shorter, anonymous-format
ICML 2027 candidate. They share `manuscript.tex`, the abstract, appendices,
bibliography and evidence registry. `\iffullreport` selects explicit expansions
for the course reader. Neither edition is an approved submission or a public
scientific release. The submitted checkpoint in `../q1/` is unchanged.

The argument distinguishes native answer meaning, truth, evidence support and
observable program transitions. Main cohort results precede selected mechanism
cases. All six original finite-cohort enclosures remain visible, including
unresolved signs. The Q2 proposals are future work, not completed Q1 results.

## Read and reconstruct

Use Python 3.11 or newer; the projection check uses only the standard library:

```powershell
python -B check.py --generate
python -B check.py
```

The check recomputes the six enclosures from the disclosed per-case ranges,
checks the complete assigned frame, coverage and suffix counts, and checks
registry/figure/claim bindings. It does **not** reconstruct native requests,
source generation, model calls, support judgments or the full experiment.
`sources.json` records hashes whose original local artifacts still need an
audience-compatible capsule. Access to that capsule is an open release gate.

Build from a fresh scratch directory, with XeLaTeX, pdfLaTeX and BibTeX on PATH:

```powershell
python -B build.py --edition report --output-dir build
python -B build.py --edition both --icml-style-zip <official-archive> --output-dir build
```

Download the ICML archive from the exact official URL in `templates.json`.
The builder checks its digest, uses the unmodified supplied files and retains
their notices. The report uses the original course styles in `../q1/style/`.
Each build creates a new candidate directory containing PDFs, source ZIPs,
compiler logs and a receipt. Source ZIPs include the styles needed by their
edition; choose `report.tex` with XeLaTeX or `icml.tex` with pdfLaTeX in Overleaf.
Nothing overwrites the last good PDF. Bibliography and cross-reference failures
stop the build; the ICML main-body marker must end by page eight.

## Evidence and review

- `claims.json`: nine scoped claims, source identities, limits and manuscript anchors.
- `numbers.json`: exact scientific values with source selectors and operations.
- `cohort.json`: per-dataset rational contrast ranges, preserving all assigned units.
- `coverage.json`: task counts by product and lane; not an independence denominator.
- `suffixes.json`: assigned continuation states and captured final graphs.
- `figure-data.json`: all six bounds with their original uncertainty meaning.
- `REVIEW.md`: author-exposed findings, dispositions and open independent-review gates.
- `HANDOFF.md`: current state, next work and precise validation boundaries.

The private source-location custody map stays outside this repository. No private
research-workbench implementation or confidential IP material is needed for the
portable calculation check. This does not imply that the underlying scientific
study has already been packaged for public reproduction.
