"""Aggregate factual player-game data into exactly one player-season row."""
import polars as pl
from .paths import PROCESSED
from .schema import assert_player_season

def build_player_seasons(player_game: pl.DataFrame | None = None):
    g = player_game if player_game is not None else pl.read_parquet(PROCESSED / "player_game.parquet")
    played = g.filter(pl.col("participated"))
    agg = played.group_by(["player_id", "player_display_name", "position", "season"]).agg([
        pl.len().alias("games_played"), pl.col("fantasy_points_ppr").sum().alias("fantasy_points_total"),
        pl.col("targets").sum(), pl.col("receptions").sum(), pl.col("carries").sum(),
        pl.col("rushing_yards").sum(), pl.col("receiving_yards").sum(), pl.col("passing_yards").sum(), pl.col("touchdowns").sum(),
        pl.col("team").drop_nulls().unique().sort().alias("teams_played"), pl.col("team").drop_nulls().n_unique().alias("team_count"),
    ]).with_columns([
        pl.col("fantasy_points_total").truediv(pl.col("games_played")).alias("fantasy_ppg"),
        pl.col("teams_played").list.first().alias("primary_team"),
    ])
    assert_player_season(agg)
    agg.write_parquet(PROCESSED / "player_season.parquet")
    return agg
