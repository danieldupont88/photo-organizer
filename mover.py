#!/usr/bin/env python3
"""Move files into YYYY/YYYY-MM[ Event]/ folders."""

from __future__ import annotations

import shutil
from pathlib import Path


def _dest_folder(base: Path, trip: dict) -> Path:
    # All files in a trip share the same folder, keyed by the trip start month
    date = trip["start_date"]
    year = date.strftime("%Y")
    month = date.strftime("%Y-%m")
    folder_name = f"{month} {trip['event']}" if trip["event"] else month
    return base / year / folder_name


def _unique_path(target: Path) -> Path:
    if not target.exists():
        return target
    stem, suffix = target.stem, target.suffix
    counter = 1
    while True:
        candidate = target.with_name(f"{stem}_{counter}{suffix}")
        if not candidate.exists():
            return candidate
        counter += 1


def move_files(trips: list[dict], dest: Path, dry_run: bool) -> None:
    total = moved = fallback = 0

    for trip in trips:
        folder = _dest_folder(dest, trip)
        for f in sorted(trip["files"], key=lambda x: x["date"]):
            total += 1
            if not f["used_exif"]:
                fallback += 1

            target = _unique_path(folder / f["path"].name)
            fallback_note = " (mod date)" if not f["used_exif"] else ""
            label = "[DRY RUN] " if dry_run else ""
            print(f"{label}{f['path'].name} -> {target}{fallback_note}")

            if not dry_run:
                folder.mkdir(parents=True, exist_ok=True)
                shutil.move(str(f["path"]), str(target))

            moved += 1

    print(f"\n{'[DRY RUN] ' if dry_run else ''}Done: {moved}/{total} files moved "
          f"({fallback} used modification date as fallback).")
