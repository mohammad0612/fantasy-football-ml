"""Schema and invariant checks used at data-layer boundaries."""
import polars as pl

POSITIONS = ("QB", "RB", "WR", "TE")

def assert_unique(df: pl.DataFrame, keys: list[str]) -> None:
    if df.select(keys).is_duplicated().sum() != 0:
        raise ValueError(f"duplicate key rows for {keys}")

def assert_player_game(df: pl.DataFrame) -> None:
    assert_unique(df, ["player_id", "game_id"])

def assert_player_season(df: pl.DataFrame) -> None:
    assert_unique(df, ["player_id", "season"])
    if "games_played" in df and df.filter((pl.col("games_played") < 0) | (pl.col("games_played") > 18)).height:
        raise ValueError("games_played must be between 0 and 18 for factual historical data")

def assert_feature_table(df: pl.DataFrame, required: list[str]) -> None:
    missing = sorted(set(required) - set(df.columns))
    if missing:
        raise ValueError(f"feature manifest mismatch; missing {len(missing)} columns: {missing}")
    assert_unique(df, ["player_id", "season"])
    for c in required:
        if df.schema[c].is_float() and df.select(pl.col(c).is_infinite().any()).item():
            raise ValueError(f"infinite feature values: {c}")
