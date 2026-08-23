"""Build a current-season board from a validated target-season feature table."""
import json
from datetime import datetime, timezone
import polars as pl
from .paths import CONFIG, OUTPUTS
from .league_config import LeagueConfig
from .train import predict, load_manifest
from .vbd import add_vbd
from .ecr import blend, join_ecr

def build_board(features: pl.DataFrame, league: LeagueConfig, ecr: pl.DataFrame | None = None):
    missing = sorted(set(load_manifest())-set(features.columns))
    if missing: raise ValueError(f"production feature matrix is incomplete; missing {len(missing)} frozen columns")
    games, ppg = predict(features)
    out = features.with_columns([pl.Series("projected_games", games), pl.Series("projected_ppg", ppg)])
    out = out.with_columns((pl.col("projected_games") * pl.col("projected_ppg")).alias("expected_points"))
    required_uncertainty = [f"points_p{q}" for q in (10,25,50,75,90)]
    missing_uncertainty = [c for c in required_uncertainty if c not in out.columns]
    if missing_uncertainty:
        raise ValueError("uncertainty inputs are missing; run the frozen calibrated joint-distribution stage before building a board (no point estimates are copied into quantiles)")
    out, repl = add_vbd(out, league)
    out = out.rename({"VBD_rank":"model_draft_rank"}).with_columns(pl.col("player_display_name").alias("player"), pl.col("primary_team").alias("team"))
    if ecr is not None: out = blend(join_ecr(out, ecr))
    return out, repl

def write_metadata(league, season, cutoff, universe_size):
    (OUTPUTS/"run_metadata.json").write_text(json.dumps({"projection_season":season,"information_cutoff":cutoff,"model_version":"model_v2","league":league.__dict__,"universe_size":universe_size,"created_at":datetime.now(timezone.utc).isoformat()},indent=2))
