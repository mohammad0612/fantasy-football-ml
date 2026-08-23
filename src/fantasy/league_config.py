from dataclasses import dataclass
from pathlib import Path
try:
    import yaml
except ImportError:  # keeps basic programmatic use working before optional install
    yaml = None

@dataclass(frozen=True)
class LeagueConfig:
    teams: int
    starters: dict[str, int]
    bench_slots: int = 6
    scoring: dict[str, float] | None = None

    def __post_init__(self):
        required = {"QB", "RB", "WR", "TE", "FLEX", "SUPERFLEX"}
        if set(self.starters) != required:
            raise ValueError(f"starters must contain {sorted(required)}")
        if self.teams < 1 or self.bench_slots < 0:
            raise ValueError("invalid league size")

    @property
    def starter_demand(self):
        return {p: self.teams * self.starters[p] for p in ("QB", "RB", "WR", "TE")}

    @classmethod
    def from_yaml(cls, path: str | Path):
        if yaml is not None:
            with open(path) as f: d = yaml.safe_load(f)
        else:
            # Minimal parser for the repository's simple scalar/mapping config.
            d = {"starters": {}, "scoring": {}}
            section = None
            for raw_line in Path(path).read_text().splitlines():
                top_level = raw_line and not raw_line[0].isspace()
                line=raw_line.strip()
                if not line or line.startswith('#'): continue
                if line.endswith(':'):
                    section=line[:-1]; continue
                k,v=(x.strip() for x in line.split(':',1)); v=v.strip('"\'')
                if top_level: section = None
                if section in ("starters","scoring"):
                    try: value = float(v) if '.' in v else int(v)
                    except ValueError: value = v
                    d[section][k] = value
                else:
                    try: d[k] = int(v)
                    except ValueError: d[k] = v
        return cls(int(d["teams"]), {k: int(v) for k, v in d["starters"].items()}, int(d.get("bench_slots", 0)), d.get("scoring", {}))
