# Final methodology

The public release exposes model_v2 only. NFLverse player-game data is reduced
to participation-aware player-seasons, then joined to leakage-safe preseason
features: multi-year production/career history, age, draft capital, team-change
flags, upcoming-team opportunity/vacancy, returning competition, and archived
preseason depth/role fields. No season-N outcomes enter features.

Two LightGBM gradient-boosted decision-tree regressors are trained: games
played and PPG. PPG eligibility is `games_played >= 5`. The expected-value
projection is their product. Quantile uncertainty is separate and uses global
strict OOS calibration plus paired standardized residual bootstrap, preserving
positive games/PPG residual dependence.

VBD subtracts position replacement points derived from configured starter demand
and projected FLEX allocation. The external ECR ranking is joined by IDs/aliases
and blended only after forecasting: 55% model rank + 45% ECR rank, selected by
strict expanding-season OOS validation. ADP is a separate future market layer.
