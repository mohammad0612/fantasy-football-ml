# Public repository audit (2026-08-23)

Repository code compiles successfully and all six invariant tests pass when
invoked directly. The optional `pytest` executable was not present in the
offline development environment, so the full pytest command is marked not run.
Script `--help` checks pass. A fresh historical download/evaluation and current
board build were not run because network name resolution was unavailable and no
raw snapshots are committed. The current-board command fails closed when the
required dated preseason feature table is absent.

The frozen 120-column model_v2 manifest, model configuration, league settings,
participation semantics, VBD logic, uncertainty interface, and ECR blend are
included. Generated parquet, model binaries, raw downloads, and run outputs
are intentionally ignored by Git.
