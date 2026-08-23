from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
RAW = DATA / "raw"
PROCESSED = DATA / "processed"
MODELS = ROOT / "models"
OUTPUTS = ROOT / "outputs"
CONFIG = ROOT / "config"

for _path in (RAW, PROCESSED, MODELS, OUTPUTS):
    _path.mkdir(parents=True, exist_ok=True)
