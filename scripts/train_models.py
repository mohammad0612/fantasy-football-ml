#!/usr/bin/env python
from _bootstrap import *
import argparse
from fantasy.train import train_models
from fantasy.paths import PROCESSED
if __name__=="__main__":
    argparse.ArgumentParser(description="Train frozen global model_v2 games and PPG LightGBMs.").parse_args(); train_models(); print("models written to models/")
