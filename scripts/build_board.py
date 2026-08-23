#!/usr/bin/env python
from _bootstrap import *
import argparse
from pathlib import Path
import polars as pl
from fantasy.paths import PROCESSED, OUTPUTS, CONFIG
from fantasy.league_config import LeagueConfig
from fantasy.production import build_board, write_metadata

def main():
    p=argparse.ArgumentParser(description="Build a current-season model/VBD board from validated preseason features."); p.add_argument("--season",type=int,required=True); p.add_argument("--features",type=Path); a=p.parse_args()
    path=a.features or (PROCESSED/f"preseason_features_{a.season}.parquet")
    if not path.exists(): raise SystemExit(f"NOT RUN: missing leakage-safe feature table {path}; run build_history/reconstruct dated preseason inputs first")
    features=pl.read_parquet(path); board,repl=build_board(features,LeagueConfig.from_yaml(CONFIG/"league.yaml")); board=board.sort("model_draft_rank"); out=OUTPUTS/f"model_board_{a.season}.csv"; board.write_csv(out); board.write_parquet(OUTPUTS/f"model_board_{a.season}.parquet"); write_metadata(LeagueConfig.from_yaml(CONFIG/"league.yaml"),a.season,"source snapshot recorded at run time",board.height); print(board.head(25)); print("replacement:",repl); print(out)
if __name__=="__main__": main()
