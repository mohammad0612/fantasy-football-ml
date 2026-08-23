import polars as pl
from .schema import POSITIONS, assert_unique

def build_universe(rosters: pl.DataFrame, season: int) -> pl.DataFrame:
    cols = [c for c in ["gsis_id", "player_id", "full_name", "player_display_name", "position", "team"] if c in rosters.columns]
    out = rosters.filter((pl.col("season") == season) & pl.col("position").is_in(POSITIONS)).select(cols)
    if "player_id" not in out.columns: out = out.rename({"gsis_id": "player_id"})
    if "player_display_name" not in out.columns: out = out.rename({"full_name": "player_display_name"})
    assert_unique(out, ["player_id"])
    return out
