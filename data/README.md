# Data

Raw and processed parquet files are intentionally not committed. The canonical
public inputs are downloaded from [nflverse](https://github.com/nflverse) via
`nflreadpy` into `data/raw/`; generated feature tables go into
`data/processed/`. `manual_adp_aliases.csv` is the only committed data file and
is an optional, small identity-resolution override. Current-season rosters,
depth charts, and ECR are snapshots: record their release/update time in
`outputs/run_metadata.json` and expect later runs to change when upstream data
changes.
