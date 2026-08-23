#!/usr/bin/env python
from _bootstrap import *
"""Download public data and build the player-game, player-season, feature, and label layers."""
import argparse
import polars as pl
from fantasy.ingest import download_history
from fantasy.player_game import build_player_game
from fantasy.player_seasons import build_player_seasons
from fantasy.features import build_features
from fantasy.team_context import build_team_context
from fantasy.labels import make_labels
from fantasy.training_table import build_training_table
from fantasy.paths import PROCESSED

def main():
    p=argparse.ArgumentParser(); p.add_argument("--start",type=int,default=2015); p.add_argument("--end",type=int,default=2025); p.add_argument("--no-download",action="store_true"); a=p.parse_args()
    if not a.no_download: download_history(range(a.start,a.end+1))
    ps=build_player_seasons(build_player_game());
    if (PROCESSED.parent/"raw"/"team_stats.parquet").exists(): build_team_context(pl.read_parquet(PROCESSED.parent/"raw"/"team_stats.parquet"))
    f=build_features(ps); labels=make_labels(ps); labels.write_parquet(PROCESSED/"labels.parquet"); build_training_table(f, labels)
    print(f"history built: {f.height:,} player-seasons")
if __name__=="__main__": main()
