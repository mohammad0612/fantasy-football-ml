"""Download public nflverse inputs into data/raw."""
from datetime import datetime, timezone
import json
import nflreadpy as nfl
from .paths import RAW, OUTPUTS

def _write(df, name):
    path = RAW / f"{name}.parquet"; df.write_parquet(path); return path

def download_history(seasons=range(2015, 2026)):
    seasons = list(seasons)
    written = {}
    for name, loader in {
        "player_stats": lambda: nfl.load_player_stats(seasons),
        "team_stats": lambda: nfl.load_team_stats(seasons),
        "rosters": lambda: nfl.load_rosters(seasons),
        "snap_counts": lambda: nfl.load_snap_counts(seasons),
        "schedules": lambda: nfl.load_schedules(seasons),
        "players_crosswalk": lambda: nfl.load_players(),
    }.items():
        try: written[name] = str(_write(loader(), name))
        except Exception as exc: print(f"warning: could not download {name}: {exc}")
    (OUTPUTS / "run_metadata.json").write_text(json.dumps({"download_timestamp": datetime.now(timezone.utc).isoformat(), "seasons": seasons, "sources": written, "nflreadpy_version": getattr(nfl, "__version__", "unknown")}, indent=2))
    return written
