import numpy as np
import polars as pl
from scipy.stats import spearmanr
from sklearn.metrics import mean_absolute_error, mean_squared_error

def metrics(actual, predicted):
    a, p = np.asarray(actual, float), np.asarray(predicted, float)
    return {"n": int(len(a)), "mae": float(mean_absolute_error(a,p)), "rmse": float(mean_squared_error(a,p)**.5), "spearman": float(spearmanr(a,p).statistic) if len(a)>1 else float("nan")}

def rank_metrics(frame, actual="actual_points", predicted="expected_points"):
    f = frame.drop_nulls([actual,predicted]); return metrics(f[actual], f[predicted])
