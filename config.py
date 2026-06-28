#!/usr/bin/env python3
"""Load and validate config.json, applying defaults for missing keys."""

import json
from pathlib import Path

DEFAULTS = {
    "home_country": "Germany",
    "trip_gap_days": 3,
    "geocode_radius_km": 7.5,
}


def load_config(path: Path) -> dict:
    config = dict(DEFAULTS)
    if path.exists():
        try:
            user = json.loads(path.read_text())
            config.update(user)
        except (json.JSONDecodeError, OSError) as e:
            print(f"Warning: could not read config '{path}': {e}. Using defaults.")
    return config
