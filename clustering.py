#!/usr/bin/env python3
"""
Cluster files into trips based on country and date proximity.

Files without GPS are assigned to the nearest date-overlapping trip,
or to a date-only group if no trip matches.
"""

from __future__ import annotations

from datetime import timedelta


_HOME_ALIASES: dict[str, list[str]] = {
    "brazil": ["brasil"],
    "germany": ["deutschland"],
    "france": ["frankreich"],
    "spain": ["españa", "espana"],
    "netherlands": ["nederland"],
    "china": ["zhongguo"],
}


def _is_home(country: str, home_country: str) -> bool:
    c = country.lower()
    h = home_country.lower()
    if c == h:
        return True
    aliases = _HOME_ALIASES.get(h, [])
    return c in aliases


def cluster_into_trips(files: list[dict], home_country: str, gap_days: int) -> list[dict]:
    sorted_files = sorted(files, key=lambda f: f["date"])

    # Separate GPS-tagged from untagged
    gps_files = [f for f in sorted_files if f["country"] is not None]
    no_gps_files = [f for f in sorted_files if f["country"] is None]

    # Build trips from GPS-tagged files
    trips = _build_trips(gps_files, home_country, gap_days)

    # Assign no-GPS files to overlapping trips or their own date groups
    _assign_untagged(no_gps_files, trips, gap_days)

    return trips


def _build_trips(gps_files: list[dict], home_country: str, gap_days: int) -> list[dict]:
    trips: list[dict] = []
    gap = timedelta(days=gap_days)

    for f in gps_files:
        matched = False
        for trip in trips:
            same_country = trip["country"] == f["country"]
            close_in_time = abs((f["date"] - trip["end_date"]).days) <= gap.days
            if same_country and close_in_time:
                trip["files"].append(f)
                trip["end_date"] = max(trip["end_date"], f["date"])
                trip["start_date"] = min(trip["start_date"], f["date"])
                matched = True
                break

        if not matched:
            trips.append({
                "country": f["country"],
                "is_home": _is_home(f["country"], home_country),
                "start_date": f["date"],
                "end_date": f["date"],
                "files": [f],
                "event": None,
            })

    return trips


def _assign_untagged(no_gps_files: list[dict], trips: list[dict], gap_days: int) -> None:
    gap = timedelta(days=gap_days)
    leftover: list[dict] = []

    for f in no_gps_files:
        best = None
        best_delta = None
        for trip in trips:
            delta = max(
                timedelta(0),
                f["date"] - trip["end_date"],
                trip["start_date"] - f["date"],
            )
            if delta <= gap and (best_delta is None or delta < best_delta):
                best = trip
                best_delta = delta

        if best is not None:
            best["files"].append(f)
            best["start_date"] = min(best["start_date"], f["date"])
            best["end_date"] = max(best["end_date"], f["date"])
        else:
            leftover.append(f)

    # Group leftover untagged files into date-only clusters
    for f in leftover:
        matched = False
        for trip in trips:
            if trip["country"] is None:
                delta = max(
                    timedelta(0),
                    f["date"] - trip["end_date"],
                    trip["start_date"] - f["date"],
                )
                if delta <= gap:
                    trip["files"].append(f)
                    trip["start_date"] = min(trip["start_date"], f["date"])
                    trip["end_date"] = max(trip["end_date"], f["date"])
                    matched = True
                    break
        if not matched:
            trips.append({
                "country": None,
                "is_home": True,
                "start_date": f["date"],
                "end_date": f["date"],
                "files": [f],
                "event": None,
            })
