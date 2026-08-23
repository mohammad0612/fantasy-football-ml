import polars as pl
from .paths import PROCESSED
from .schema import assert_unique

def build_training_table(features=None, labels=None):
    features = features if features is not None else pl.read_parquet(PROCESSED / "model_features.parquet")
    labels = labels if labels is not None else pl.read_parquet(PROCESSED / "labels.parquet")
    out = features.join(labels, on=["player_id", "season"], how="inner")
    assert_unique(out, ["player_id", "season"])
    out.write_parquet(PROCESSED / "training_table.parquet")
    return out
