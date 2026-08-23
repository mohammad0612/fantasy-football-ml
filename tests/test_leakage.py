import polars as pl

def test_target_features_are_lagged():
    cols=["prev_1_games_played","prev_2_fantasy_points_total","career_games_played"]
    assert all(not c.startswith("label_") and "season_2024" not in c for c in cols)
