# Reproducibility

Deterministic given identical raw snapshots: player-game participation,
player-season aggregation, leakage-safe feature construction, model training
with the recorded seed/config, VBD, ranks, and rank blending. The repository
does not commit large source files. `nflreadpy` downloads public nflverse
datasets into `data/raw/`; current preseason rosters/depth charts and ECR are
time-varying, so a later board may differ. `outputs/run_metadata.json` records
the projection season, cutoff, package/source metadata, and league settings.

The public scripts fail explicitly when a required 2026 feature snapshot is
missing. They never use season-N regular-season outcomes or silently zero-fill
missing frozen features.
