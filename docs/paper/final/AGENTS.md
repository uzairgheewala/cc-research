# Full Q1 report and ICML candidate

Tickets: DLV-06, DLV-11.

This directory owns the final-report manuscript, separate from the submitted
checkpoint in `../q1/`. The checkpoint's frozen contract is unchanged.

`report.tex` is the course edition. `icml.tex` is a shorter scientific edition,
not an approved submission. Share numerical and evidence projections; keep
edition-specific narrative choices explicit. Never treat successful compilation
or an author review as independent scientific review.

All empirical quantities must use `numbers.json` through `\nm{key}`. Recompute
the six cohort enclosures using `check.py`; do not substitute sampling intervals,
drop unresolved assigned units, pool repeated arms or relabel the delivery variant
as stock Copilot. Raw/private sources stay outside Git. `sources.json` contains
portable identities and digests, not an audience-complete evidence release.

Run `check.py` and the repository milestone gates before committing. Build in a
new scratch directory with `build.py --output-dir <path>`; preserve prior PDFs.
Review every page before advancing visual-review status. Keep findings and
release gaps in `HANDOFF.md` and `REVIEW.md`.
