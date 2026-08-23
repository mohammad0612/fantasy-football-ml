"""Optional dependence-aware uncertainty layer.

The production implementation samples paired standardized games/PPG residuals
from prior OOS rows. This module intentionally fails clearly when the frozen
calibration artifacts are not present rather than fabricating uncertainty.
"""
import numpy as np

def paired_standardized_bootstrap(games_point, ppg_point, games_scale, ppg_scale, residual_library, n_sims=5000, seed=20260822):
    if not residual_library: raise ValueError("residual library is empty; run historical calibration first")
    rng = np.random.default_rng(seed); idx = rng.integers(0, len(residual_library), size=(len(games_point), n_sims))
    g = np.asarray([residual_library[i][0] for i in idx.flat]).reshape(idx.shape) * np.asarray(games_scale)[:, None]
    p = np.asarray([residual_library[i][1] for i in idx.flat]).reshape(idx.shape) * np.asarray(ppg_scale)[:, None]
    points = np.clip(np.asarray(games_point)[:, None] + g, 0, 17) * (np.asarray(ppg_point)[:, None] + p)
    qs = np.quantile(points, [.1, .25, .5, .75, .9], axis=1).T
    return {f"points_p{int(q*100)}": qs[:, i] for i, q in enumerate((.1,.25,.5,.75,.9))}
