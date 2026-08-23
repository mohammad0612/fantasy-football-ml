"""ECR joining with explicit match status; ECR is not ADP."""
import re
import polars as pl

def clean_name(value):
    return re.sub(r"[^a-z0-9]", "", str(value or "").lower().replace("jr", "").replace("sr", ""))

def join_ecr(board: pl.DataFrame, ecr: pl.DataFrame, aliases: pl.DataFrame | None = None):
    b = board.with_columns(pl.col("player").map_elements(clean_name, return_dtype=pl.String).alias("_name_key"))
    e = ecr.with_columns(pl.col("player").map_elements(clean_name, return_dtype=pl.String).alias("_name_key"))
    if aliases is not None and aliases.height:
        e = e.join(aliases, on="_name_key", how="left")
    e = e.unique("_name_key", keep="first")
    out = b.join(e.select(["_name_key", "ecr_rank"]), on="_name_key", how="left").with_columns(pl.when(pl.col("ecr_rank").is_not_null()).then(pl.lit("matched")).otherwise(pl.lit("unmatched")).alias("ecr_status"))
    return out.drop("_name_key")

def blend(board: pl.DataFrame, model_weight=.55, ecr_weight=.45):
    n = board.height
    out = board.with_columns((pl.col("model_draft_rank") / n).alias("_model_norm"), (pl.col("ecr_rank").fill_null(n+1) / n).alias("_ecr_norm"))
    return out.with_columns((model_weight*pl.col("_model_norm") + ecr_weight*pl.col("_ecr_norm")).alias("blended_score")).with_columns(pl.col("blended_score").rank("ordinal").alias("blended_rank")).drop(["_model_norm","_ecr_norm"])
