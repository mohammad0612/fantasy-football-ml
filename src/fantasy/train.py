"""Frozen model_v2 training: global LightGBM games and PPG regressors."""
import json
import joblib
import numpy as np
import polars as pl
from lightgbm import LGBMRegressor
from .paths import PROCESSED, MODELS, CONFIG

def load_manifest(): return json.loads((CONFIG / "features_v2.json").read_text())["features"]

def make_model():
    cfg = json.loads((CONFIG / "model_v2.json").read_text())["lightgbm"]
    return LGBMRegressor(objective="regression", verbose=-1, **cfg)

def train_models(table=None):
    table = table if table is not None else pl.read_parquet(PROCESSED / "training_table.parquet")
    cols = load_manifest(); missing = sorted(set(cols)-set(table.columns))
    if missing: raise ValueError(f"training table missing frozen features: {missing}")
    x = table.select(cols).fill_null(0).to_numpy()
    gm = make_model().fit(x, table["label_games_played"].to_numpy())
    eligible = table.filter(pl.col("label_games_played") >= 5)
    pm = make_model().fit(eligible.select(cols).fill_null(0).to_numpy(), eligible["label_fantasy_ppg"].to_numpy())
    joblib.dump({"model": gm, "features": cols, "version": "model_v2"}, MODELS / "games_model.joblib")
    joblib.dump({"model": pm, "features": cols, "version": "model_v2", "ppg_min_games": 5}, MODELS / "ppg_model.joblib")
    return gm, pm

def predict(table, games_model=None, ppg_model=None):
    cols = load_manifest(); x = table.select(cols).fill_null(0).to_numpy()
    gm = games_model or joblib.load(MODELS / "games_model.joblib")["model"]
    pm = ppg_model or joblib.load(MODELS / "ppg_model.joblib")["model"]
    games = np.clip(gm.predict(x), 0, 17); ppg = np.clip(pm.predict(x), 0, None)
    return games, ppg
