"""Leakage-safe historical features. Every lag for season N is from < N."""
import polars as pl
from .paths import RAW, PROCESSED
from .schema import assert_unique

HISTORY = ["games_played", "fantasy_points_total", "fantasy_ppg", "fantasy_ppg_stdev", "targets", "receptions", "carries", "rushing_yards", "receiving_yards", "passing_yards", "touchdowns", "avg_snap_pct", "target_share_avg", "air_yards_share_avg", "team_pass_rate", "team_plays_per_game", "team_pass_attempts_per_game", "team_rush_attempts_per_game"]

def build_features(player_seasons=None):
    s = player_seasons if player_seasons is not None else pl.read_parquet(PROCESSED / "player_season.parquet")
    context_path = PROCESSED / "team_offensive_context.parquet"
    if context_path.exists() and "primary_team" in s.columns:
        context = pl.read_parquet(context_path)
        keep = [c for c in ["team", "season", "team_pass_rate", "team_plays_per_game", "team_pass_attempts_per_game", "team_rush_attempts_per_game"] if c in context.columns]
        s = s.join(context.select(keep), left_on=["primary_team", "season"], right_on=["team", "season"], how="left")
    for c in HISTORY:
        if c not in s.columns: s = s.with_columns(pl.lit(0.0).alias(c))
    s = s.sort(["player_id", "season"])
    crosswalk = RAW / "players_crosswalk.parquet"
    if crosswalk.exists():
        px = pl.read_parquet(crosswalk)
        keep = [c for c in ["gsis_id", "birth_date", "draft_year", "draft_round", "draft_pick", "rookie_year"] if c in px.columns]
        if "gsis_id" in keep: s = s.join(px.select(keep).unique("gsis_id"), left_on="player_id", right_on="gsis_id", how="left")
    expr = []
    for c in HISTORY:
        for i in (1, 2, 3): expr.append(pl.col(c).shift(i).over("player_id").alias(f"prev_{i}_{c}"))
        expr += [pl.col(c).shift(1).over("player_id").cum_sum().alias(f"career_{c}")]
    out = s.with_columns(expr)
    for c in HISTORY:
        out = out.with_columns([((pl.col(f"prev_1_{c}") + pl.col(f"prev_2_{c}")) / 2).alias(f"{c}_2yr_avg"), (pl.col(f"prev_1_{c}")*.6 + pl.col(f"prev_2_{c}")*.3 + pl.col(f"prev_3_{c}")*.1).alias(f"{c}_3yr_weighted")])
    if "birth_date" in out.columns:
        out = out.with_columns(((pl.date(pl.col("season"), 9, 1) - pl.col("birth_date").cast(pl.Date, strict=False)).dt.total_days()/365.25).alias("age_at_season_start"))
    else: out = out.with_columns(pl.lit(None).cast(pl.Float64).alias("age_at_season_start"))
    out = out.with_columns([
        (pl.col("age_at_season_start") ** 2).alias("age_squared"),
        pl.lit(False).alias("is_rookie"),
        (pl.col("primary_team") != pl.col("primary_team").shift(1).over("player_id")).fill_null(False).alias("team_change"),
        pl.col("position").replace_strict({"QB": 0, "RB": 1, "WR": 2, "TE": 3}, default=None).alias("position_code"),
    ])
    if "rookie_year" in out.columns:
        out = out.with_columns((pl.col("rookie_year") == pl.col("season")).fill_null(False).alias("is_rookie"))
    assert_unique(out, ["player_id", "season"])
    out.write_parquet(PROCESSED / "model_features.parquet")
    return out
