import polars as pl
from fantasy.schema import assert_player_season

def test_player_season_key_unique():
    assert_player_season(pl.DataFrame({"player_id":["p"],"season":[2024],"games_played":[10]}))
