# Fantasy Football ML Draft Rankings

A reproducible full-PPR redraft fantasy-football projection and ranking system.
The model predicts games played and fantasy points per game separately, combines
them into expected season points, converts projections into league-specific
Value Based Drafting (VBD), and blends the model ranking with preseason Expert
Consensus Rankings (ECR).

```text
NFLverse → leakage-safe preseason features → Games + PPG LightGBM models
         → expected points → league VBD → model rank + ECR → 55/45 board
```

## Installation and quick start

```bash
git clone <repository-url>
cd fantasy-football-ml
python -m venv .venv
source .venv/bin/activate       # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python scripts/build_history.py
python scripts/train_models.py
python scripts/evaluate_models.py
python scripts/build_board.py --season 2026
```

The first command downloads public nflverse inputs. Current-season board
construction requires a dated preseason roster/depth feature table; if it is
not available, the board command stops instead of filling features with zero.
Use `python scripts/<name>.py --help` for options.

## Methodology

`games_played` is the count of distinct player-games with positive offensive
participation (snap counts where available, stat-event fallback otherwise), not
the number of stat rows. Player-season rows are unique by `player_id + season`.
All season-N features use information available before season N. The two global
LightGBM gradient-boosted decision-tree regressors use the frozen model_v2
features and walk-forward splits; the PPG model is trained on players with at
least five games. Expected points are `predicted_games × predicted_ppg`.

The default league is 10 teams, 1 QB, 2 RB, 2 WR, 1 TE, 2 FLEX, full PPR. FLEX
slots are allocated to the highest projected remaining RB/WR/TE players, never
divided equally. Change `config/league.yaml` to recompute replacement and VBD.

Uncertainty is an optional dependence-aware paired standardized residual
bootstrap (P10/P25/P50/P75/P90); expected points remains the point forecast.
ECR is an external expert ranking, not ADP. The frozen strict expanding-season
blend is 55% model rank / 45% ECR rank. ADP is intentionally not part of the
core pipeline.

## Historical benchmark

On the frozen canonical 2020–2025 matched evaluation population, the research
snapshot produced approximately: model_v2 Spearman **0.746** (rank error
75.97), ECR **0.724** (79.56), and strict OOS 55/45 blend **0.757** (73.81).
`evaluate_models.py` recomputes metrics from downloaded data; upstream source
updates can cause small differences.

## Data and reproducibility

See [data/README.md](data/README.md) and [REPRODUCIBILITY.md](REPRODUCIBILITY.md).
Historical feature construction and training are deterministic given identical
raw snapshots and the recorded config/seed. Current rosters, depth charts, and
ECR are source-dependent and change as upstream releases update. Run metadata
records the cutoff and versions used. No raw/generated parquet or credentials
are committed.

On macOS, if LightGBM cannot load OpenMP, install it with `brew install libomp`.

## Project layout

Canonical code is under `src/fantasy/`; the four scripts are the supported
entry points. `reports/` contains the methodology and model card. Historical
experiments, rejected variants, and private research artifacts are excluded.
