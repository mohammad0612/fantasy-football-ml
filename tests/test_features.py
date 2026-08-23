import polars as pl
from fantasy.schema import assert_feature_table

def test_feature_key_and_manifest():
    df=pl.DataFrame({"player_id":["p"],"season":[2024],"x":[1.0]}); assert_feature_table(df,["x"])
