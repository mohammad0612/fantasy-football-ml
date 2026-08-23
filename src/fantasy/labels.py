import polars as pl

def make_labels(player_seasons: pl.DataFrame) -> pl.DataFrame:
    return player_seasons.select(["player_id", "season", pl.col("games_played").alias("label_games_played"), pl.col("fantasy_ppg").alias("label_fantasy_ppg"), pl.col("fantasy_points_total").alias("label_fantasy_points_total")])
