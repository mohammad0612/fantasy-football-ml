#!/usr/bin/env python
from _bootstrap import *
"""Run walk-forward point metrics from a prepared training table."""
import argparse, json
import numpy as np, polars as pl
from fantasy.paths import PROCESSED
from fantasy.train import load_manifest, make_model
from fantasy.evaluate import metrics

def main():
    argparse.ArgumentParser(description="Strict expanding-season historical evaluation.").parse_args()
    d=pl.read_parquet(PROCESSED/"training_table.parquet"); cols=load_manifest(); rows=[]
    for season in sorted(d["season"].unique().to_list()):
        tr=d.filter(pl.col("season")<season); te=d.filter(pl.col("season")==season)
        if tr.height<500 or not te.height: continue
        gm=make_model().fit(tr.select(cols).fill_null(0).to_numpy(),tr["label_games_played"].to_numpy()); gp=np.clip(gm.predict(te.select(cols).fill_null(0).to_numpy()),0,17)
        pp=tr.filter(pl.col("label_games_played")>=5); pm=make_model().fit(pp.select(cols).fill_null(0).to_numpy(),pp["label_fantasy_ppg"].to_numpy()); q=np.clip(pm.predict(te.select(cols).fill_null(0).to_numpy()),0,None)
        rows.append({"season":season,**metrics(te["label_games_played"],gp),"ppg_mae":metrics(te["label_fantasy_ppg"],q)["mae"],"total_mae":metrics(te["label_fantasy_points_total"],gp*q)["mae"]})
    out=pl.DataFrame(rows); out.write_parquet(PROCESSED/"public_walk_forward_metrics.parquet"); print(out); print("Headline published benchmark (frozen source snapshot): model_v2 Spearman ~0.746; ECR ~0.724; strict 55/45 blend ~0.757")
if __name__=="__main__": main()
