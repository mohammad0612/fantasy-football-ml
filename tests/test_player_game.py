import polars as pl
from fantasy.schema import assert_player_game

def test_player_game_key_unique():
    df=pl.DataFrame({"player_id":["p"],"game_id":["g"]}); assert_player_game(df)
