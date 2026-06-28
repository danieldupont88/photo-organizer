#!/usr/bin/env python3
"""
photo-organizer: Move photos and videos into YYYY/YYYY-MM[ Event]/ folders.

Usage:
    python organize.py <source> <dest> [--event "Event Name"] [--dry-run]
"""

import argparse
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

SUPPORTED_EXTENSIONS = {
    ".jpg", ".jpeg", ".png", ".gif", ".bmp", ".tiff", ".tif", ".heic", ".heif",
    ".webp", ".raw", ".cr2", ".cr3", ".nef", ".arw", ".dng", ".orf", ".rw2",
    ".mp4", ".mov", ".avi", ".mkv", ".m4v", ".3gp", ".wmv", ".mts", ".m2ts",
}


def get_exif_date(path: Path) -> datetime | None:
    try:
        result = subprocess.run(
            ["exiftool", "-DateTimeOriginal", "-CreateDate", "-s3", "-d", "%Y-%m-%d %H:%M:%S", str(path)],
            capture_output=True, text=True, timeout=10,
        )
        for line in result.stdout.strip().splitlines():
            line = line.strip()
            if line and not line.startswith("0000"):
                return datetime.strptime(line, "%Y-%m-%d %H:%M:%S")
    except (subprocess.TimeoutExpired, FileNotFoundError, ValueError):
        pass
    return None


def get_date(path: Path) -> tuple[datetime, bool]:
    """Returns (date, used_exif). Falls back to file modification date."""
    exif_date = get_exif_date(path)
    if exif_date:
        return exif_date, True
    return datetime.fromtimestamp(path.stat().st_mtime), False


def dest_folder(base: Path, date: datetime, event: str | None) -> Path:
    year = date.strftime("%Y")
    month = date.strftime("%Y-%m")
    folder_name = f"{month} {event}" if event else month
    return base / year / folder_name


def unique_path(target: Path) -> Path:
    if not target.exists():
        return target
    stem, suffix = target.stem, target.suffix
    counter = 1
    while True:
        candidate = target.with_name(f"{stem}_{counter}{suffix}")
        if not candidate.exists():
            return candidate
        counter += 1


def organize(source: Path, dest: Path, event: str | None, dry_run: bool) -> None:
    files = [p for p in source.rglob("*") if p.is_file() and p.suffix.lower() in SUPPORTED_EXTENSIONS]

    if not files:
        print("No supported files found.")
        return

    moved = skipped = fallback = 0

    for file in sorted(files):
        date, used_exif = get_date(file)
        if not used_exif:
            fallback += 1

        folder = dest_folder(dest, date, event)
        target = unique_path(folder / file.name)

        label = "[DRY RUN] " if dry_run else ""
        fallback_note = " (mod date)" if not used_exif else ""
        print(f"{label}{file} -> {target}{fallback_note}")

        if not dry_run:
            folder.mkdir(parents=True, exist_ok=True)
            shutil.move(str(file), str(target))

        moved += 1

    print(f"\n{'[DRY RUN] ' if dry_run else ''}Done: {moved} files moved ({fallback} used modification date as fallback).")


def main() -> None:
    parser = argparse.ArgumentParser(description="Organize photos and videos by date.")
    parser.add_argument("source", type=Path, help="Source directory")
    parser.add_argument("dest", type=Path, help="Destination directory")
    parser.add_argument("--event", type=str, default=None, help="Optional event name (e.g. 'Italy Vacation')")
    parser.add_argument("--dry-run", action="store_true", help="Preview without moving files")
    args = parser.parse_args()

    if not args.source.is_dir():
        print(f"Error: source '{args.source}' is not a directory.", file=sys.stderr)
        sys.exit(1)

    organize(args.source, args.dest, args.event, args.dry_run)


if __name__ == "__main__":
    main()
