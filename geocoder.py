#!/usr/bin/env python3
"""
Reverse geocode GPS coordinates to country names using Nominatim (OpenStreetMap).

Caches results locally. Skips API calls for coordinates within `radius_km`
of an already-cached point.
"""

from __future__ import annotations

import json
import math
import time
from pathlib import Path

import urllib.request
import urllib.parse

NOMINATIM_URL = "https://nominatim.openstreetmap.org/reverse"
USER_AGENT = "photo-organizer/1.0 (https://github.com/your-username/photo-organizer)"


def _haversine_km(lat1, lon1, lat2, lon2) -> float:
    R = 6371
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat / 2) ** 2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2) ** 2
    return R * 2 * math.asin(math.sqrt(a))


class Geocoder:
    def __init__(self, cache_path: Path, radius_km: float = 7.5):
        self._cache_path = cache_path
        self._radius_km = radius_km
        self._cache: list[dict] = self._load_cache()
        self._last_request = 0.0

    def _load_cache(self) -> list[dict]:
        if self._cache_path.exists():
            try:
                return json.loads(self._cache_path.read_text())
            except (json.JSONDecodeError, OSError):
                pass
        return []

    def _save_cache(self) -> None:
        self._cache_path.write_text(json.dumps(self._cache, indent=2))

    def _lookup_cache(self, lat: float, lon: float) -> str | None:
        for entry in self._cache:
            if _haversine_km(lat, lon, entry["lat"], entry["lon"]) <= self._radius_km:
                return entry["country"]
        return None

    def _lookup_api(self, lat: float, lon: float) -> str | None:
        elapsed = time.monotonic() - self._last_request
        if elapsed < 1.1:
            time.sleep(1.1 - elapsed)

        params = urllib.parse.urlencode({"lat": lat, "lon": lon, "format": "json", "zoom": 3})
        req = urllib.request.Request(f"{NOMINATIM_URL}?{params}", headers={"User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(req, timeout=10) as resp:
                data = json.loads(resp.read())
            self._last_request = time.monotonic()
            country = data.get("address", {}).get("country")
            if country:
                self._cache.append({"lat": lat, "lon": lon, "country": country})
                self._save_cache()
            return country
        except Exception:
            return None

    def country_for(self, lat: float, lon: float) -> str | None:
        cached = self._lookup_cache(lat, lon)
        if cached:
            return cached
        return self._lookup_api(lat, lon)

    def resolve(self, files: list[dict]) -> list[dict]:
        total_with_gps = sum(1 for f in files if f["lat"] is not None)
        resolved = 0

        for f in files:
            if f["lat"] is None:
                f["country"] = None
                continue
            country = self.country_for(f["lat"], f["lon"])
            f["country"] = country
            resolved += 1
            if resolved % 10 == 0:
                print(f"  Geocoded {resolved}/{total_with_gps} GPS-tagged files...", end="\r")

        if total_with_gps:
            print(f"  Geocoded {total_with_gps}/{total_with_gps} GPS-tagged files.    ")

        return files
