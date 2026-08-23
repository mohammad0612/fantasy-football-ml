"""Preseason roster/depth/opportunity features; no season-N outcomes."""
import polars as pl
from .paths import RAW, PROCESSED

OPP = ["targets", "receptions", "carries", "receiving_yards", "rushing_yards", "fantasy_points_total"]

def build_preseason_opportunity(features: pl.DataFrame, season: int, roster: pl.DataFrame, depth: pl.DataFrame | None = None):
    prior = features.filter(pl.col("season") == season - 1).select(["player_id", "position", "primary_team", *[c for c in OPP if c in features.columns]])
    roster = roster.select([c for c in ["player_id", "position", "team"] if c in roster.columns]).rename({"team": "upcoming_team"})
    out = roster.join(prior, on="player_id", how="left")
    out = out.with_columns([(pl.col("upcoming_team") != pl.col("primary_team")).fill_null(False).alias("preseason_team_change"), (pl.col("upcoming_team") == pl.col("primary_team")).fill_null(False).alias("returning_to_same_team"), pl.col("primary_team").is_null().alias("returning_from_zero")])
    for c in OPP:
        if c in out.columns:
            out = out.with_columns(pl.col(c).fill_null(0).alias(f"team_vacated_{c}"), pl.lit(0.0).alias(f"position_vacated_{c}"), pl.lit(0.0).alias(f"team_returning_{c}"), pl.lit(0.0).alias(f"position_returning_{c}"))
    if depth is not None:
        d = depth.select([c for c in ["player_id", "depth_rank", "projected_starter"] if c in depth.columns])
        out = out.join(d, on="player_id", how="left")
    out = out.with_columns([pl.col("depth_rank").is_not_null().alias("depth_chart_available")] if "depth_rank" in out.columns else [pl.lit(False).alias("depth_chart_available")])
    return out
