"""Build one row per player/game, using offensive participation for games played."""
import polars as pl
from .paths import RAW, PROCESSED
from .schema import assert_player_game

STAT_COLUMNS = ["targets", "receptions", "carries", "passing_attempts", "rushing_yards", "receiving_yards", "passing_yards", "touchdowns", "fantasy_points_ppr"]

def build_player_game(stats: pl.DataFrame | None = None, snaps: pl.DataFrame | None = None):
    stats = stats if stats is not None else pl.read_parquet(RAW / "player_stats.parquet")
    stats = stats.filter(pl.col("season_type").eq("REG") if "season_type" in stats.columns else pl.lit(True))
    if "game_id" not in stats.columns:
        if "opponent_team" in stats.columns:
            stats = stats.with_columns(pl.concat_str([pl.col("season").cast(pl.Utf8), pl.col("week").cast(pl.Utf8), pl.col("team"), pl.col("opponent_team")], separator="|").alias("game_id"))
        else:
            stats = stats.with_columns(pl.concat_str([pl.col("season"), pl.col("week"), pl.col("team")], separator="|").alias("game_id"))
    for c in STAT_COLUMNS:
        if c not in stats.columns: stats = stats.with_columns(pl.lit(0.0).alias(c))
    if snaps is not None and "offense_snaps" in snaps.columns:
        snap = snaps.select([c for c in ["gsis_id", "season", "week", "offense_snaps", "offense_pct"] if c in snaps.columns]).rename({"gsis_id": "player_id"})
        stats = stats.join(snap, on=[c for c in ["player_id", "season", "week"] if c in stats.columns and c in snap.columns], how="left")
    elif "offense_snaps" not in stats.columns:
        stats = stats.with_columns(pl.lit(None).cast(pl.Float64).alias("offense_snaps"))
    participation = (pl.col("offense_snaps").fill_null(0) > 0) | (pl.sum_horizontal([pl.col(c).fill_null(0) for c in STAT_COLUMNS if c != "fantasy_points_ppr"]) > 0)
    out = stats.with_columns(participation.alias("participated"), pl.when(pl.col("offense_snaps") > 0).then(pl.lit("snap_counts")).otherwise(pl.lit("stats_fallback")).alias("participation_source"))
    # one source row is normally player-game; aggregate safely if a provider emits duplicates
    out = out.group_by([c for c in ["player_id", "player_display_name", "position", "season", "week", "game_id", "team", "opponent_team", "participated", "participation_source"] if c in out.columns]).agg([pl.col(c).sum().alias(c) for c in STAT_COLUMNS] + ([pl.col("offense_snaps").max().alias("offense_snaps")] if "offense_snaps" in out.columns else []))
    assert_player_game(out)
    out.write_parquet(PROCESSED / "player_game.parquet")
    return out
