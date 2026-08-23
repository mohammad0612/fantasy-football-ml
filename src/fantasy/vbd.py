"""League-aware starter/FLEX replacement and VBD calculations."""
import math
import polars as pl

POSITIONS = ("QB", "RB", "WR", "TE")
FLEX = ("RB", "WR", "TE")

def _take(rows, count, positions, selected, key):
    pool = [r for r in rows if r["position"] in positions and r["_idx"] not in selected]
    pool.sort(key=lambda r: (-float(r.get(key) or 0), r["_idx"]))
    selected.update(r["_idx"] for r in pool[:count])
    return pool[:count]

def replacement_levels(frame: pl.DataFrame, league, key="expected_points"):
    rows = [dict(r) for r in frame.select(["player_id", "position", key]).with_row_index("_idx").to_dicts() if r["position"] in POSITIONS]
    selected, counts = set(), {p: 0 for p in POSITIONS}
    for p, n in league.starter_demand.items():
        take = _take(rows, n, (p,), selected, key); counts[p] += len(take)
    flex = _take(rows, league.teams * league.starters["FLEX"], FLEX, selected, key)
    for r in flex: counts[r["position"]] += 1
    sf = _take(rows, league.teams * league.starters["SUPERFLEX"], POSITIONS, selected, key)
    for r in sf: counts[r["position"]] += 1
    replacement = {}
    replacement_player = {}
    for p in POSITIONS:
        rem = [r for r in rows if r["position"] == p and r["_idx"] not in selected]
        rem.sort(key=lambda r: (-float(r.get(key) or 0), r["_idx"]))
        replacement[p] = float(rem[0][key]) if rem else float("nan")
        replacement_player[p] = rem[0].get("player_id") if rem else None
    return replacement, replacement_player, counts

def add_vbd(frame: pl.DataFrame, league):
    repl, repl_player, counts = replacement_levels(frame, league)
    out = frame.with_columns([
        pl.col("expected_points").rank("ordinal", descending=True).alias("points_rank"),
        pl.col("expected_points").rank("ordinal", descending=True).over("position").alias("position_rank"),
        pl.col("position").replace(repl, default=None).alias("replacement_points"),
    ]).with_columns([
        (pl.col("expected_points") - pl.col("replacement_points")).alias("VBD_expected"),
        *[(pl.col(f"points_p{q}") - pl.col("replacement_points")).alias(f"VBD_p{q}") for q in (10, 25, 50, 75, 90) if f"points_p{q}" in frame.columns],
    ]).with_columns([
        pl.col("VBD_expected").rank("ordinal", descending=True).alias("VBD_rank"),
        (pl.col("points_p90") - pl.col("points_p10")).alias("uncertainty_width") if {"points_p10", "points_p90"}.issubset(frame.columns) else pl.lit(None).alias("uncertainty_width"),
    ])
    out = out.with_columns([
        pl.col("VBD_expected").alias("model_draft_rank_score"),
        (pl.col("VBD_expected") - pl.col("VBD_p10")).alias("downside_gap") if "VBD_p10" in out.columns else pl.lit(None).alias("downside_gap"),
        (pl.col("VBD_p90") - pl.col("VBD_expected")).alias("upside_gap") if "VBD_p90" in out.columns else pl.lit(None).alias("upside_gap"),
    ])
    return out, {p: {"replacement_points": repl[p], "replacement_player_id": repl_player[p], "selected_count": counts[p], "flex_count": counts[p] - league.starter_demand[p]} for p in POSITIONS}
