#!/usr/bin/env python3
"""Read EXIF date and GPS coordinates from photo/video files using exiftool."""

from __future__ import annotations

import re
import subprocess
from datetime import datetime
from pathlib import Path

# Matches Screenshot_2019-06-15-22-00-49_... or IMG_20190525_...
_FILENAME_DATE_RE = re.compile(r'(\d{4})[-_](\d{2})[-_](\d{2})')

SUPPORTED_EXTENSIONS = {
    ".jpg", ".jpeg", ".png", ".gif", ".bmp", ".tiff", ".tif", ".heic", ".heif",
    ".webp", ".raw", ".cr2", ".cr3", ".nef", ".arw", ".dng", ".orf", ".rw2",
    ".mp4", ".mov", ".avi", ".mkv", ".m4v", ".3gp", ".wmv", ".mts", ".m2ts",
}


def extract_metadata(source: Path, exclude: Path | None = None) -> list[dict]:
    def _is_excluded(p: Path) -> bool:
        if exclude is None:
            return False
        return p == exclude or str(p).startswith(str(exclude) + "/")

    files = [
        p for p in source.rglob("*")
        if p.is_file() and p.suffix.lower() in SUPPORTED_EXTENSIONS and not _is_excluded(p)
    ]
    return [_read(f) for f in sorted(files)]


def _read(path: Path) -> dict:
    date, used_exif = _get_date(path)
    lat, lon = _get_gps(path)
    return {"path": path, "date": date, "used_exif": used_exif, "lat": lat, "lon": lon}


def _get_date(path: Path) -> tuple[datetime, bool]:
    try:
        result = subprocess.run(
            ["exiftool", "-DateTimeOriginal", "-CreateDate", "-s3", "-d", "%Y-%m-%d %H:%M:%S", str(path)],
            capture_output=True, text=True, timeout=10,
        )
        for line in result.stdout.strip().splitlines():
            line = line.strip()
            if line and not line.startswith("0000"):
                return datetime.strptime(line, "%Y-%m-%d %H:%M:%S"), True
    except (subprocess.TimeoutExpired, FileNotFoundError, ValueError):
        pass

    # Try to extract date from filename (e.g. Screenshot_2019-06-15-... or IMG_20190525_...)
    m = _FILENAME_DATE_RE.search(path.stem)
    if m:
        try:
            return datetime(int(m.group(1)), int(m.group(2)), int(m.group(3))), False
        except ValueError:
            pass

    return datetime.fromtimestamp(path.stat().st_mtime), False


def _get_gps(path: Path) -> tuple[float | None, float | None]:
    try:
        result = subprocess.run(
            ["exiftool", "-GPSLatitude#", "-GPSLongitude#", "-s3", str(path)],
            capture_output=True, text=True, timeout=10,
        )
        lines = result.stdout.strip().splitlines()
        if len(lines) >= 2:
            return float(lines[0].strip()), float(lines[1].strip())
    except (subprocess.TimeoutExpired, FileNotFoundError, ValueError):
        pass
    return None, None
