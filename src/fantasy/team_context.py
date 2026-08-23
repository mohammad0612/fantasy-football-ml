import polars as pl

def build_team_context(team_stats: pl.DataFrame) -> pl.DataFrame:
    """Use team pass/rush attempts, never player targets, for team rates."""
    cols = team_stats.columns
    pa = next((c for c in ["attempts", "pass_attempts", "passing_attempts"] if c in cols), None)
    ra = next((c for c in ["rush_attempts", "rushing_attempts", "carries"] if c in cols), None)
    if not pa or not ra: raise ValueError("team_stats needs pass and rush attempt columns")
    return team_stats.group_by(["team", "season"]).agg([pl.col(pa).sum().alias("team_pass_attempts"), pl.col(ra).sum().alias("team_rush_attempts")]).with_columns((pl.col("team_pass_attempts")/(pl.col("team_pass_attempts")+pl.col("team_rush_attempts"))).alias("team_pass_rate"))
