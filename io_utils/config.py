# dimension_explorer/io/config.py
import json
from pathlib import Path
from typing import Optional, Dict

CONFIG_FILE = Path.home() / ".dimension_explorer_config.json"


def export_config_json(cfg: Dict) -> Path:
    p = CONFIG_FILE
    with p.open("w", encoding="utf8") as f:
        json.dump(cfg, f, indent=2)
    return p


def import_config_json() -> Optional[Dict]:
    p = CONFIG_FILE
    if not p.exists():
        return None
    with p.open("r", encoding="utf8") as f:
        return json.load(f)
