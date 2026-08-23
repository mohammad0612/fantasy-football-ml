# Model card

**Version:** model_v2. **Targets:** factual games played and fantasy PPG, then
season full-PPR points. **Positions:** QB/RB/WR/TE. **Training:** expanding
walk-forward historical seasons; no random player-season split. **Models:** two
global LightGBM regressors, 200 trees, depth 4, learning rate .05, minimum leaf
20, one thread. **PPG eligibility:** at least 5 games. **League:** default
10-team, two-FLEX full PPR. **Blend:** strict-OOS 55% model / 45% ECR.

Frozen benchmark: model Spearman ~.746 / rank error 75.97; ECR ~.724 / 79.56;
blend ~.757 / 73.81. Known weaknesses include rookies, returning-from-zero
players, subgroup uncertainty calibration, and dependence on the quality and
timing of preseason roster/depth/ECR snapshots.
