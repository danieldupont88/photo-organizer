#!/usr/bin/env python3
"""
photo-organizer: Move photos and videos into YYYY/YYYY-MM[ Event]/ folders.

Detects trips by GPS country, clusters by date proximity, and prompts
the user to confirm or rename suggested event names before moving files.

Usage:
    python organize.py <source> <dest> [--dry-run]
    python organize.py <source> <dest> --event "Manual Name"  # skip auto-detect
"""

import argparse
import shutil
import sys
from pathlib import Path

from metadata import extract_metadata
from geocoder import Geocoder
from clustering import cluster_into_trips
from interactive import confirm_trips
from mover import move_files
from config import load_config

PROJECT_DIR = Path(__file__).resolve().parent


def main() -> None:
    parser = argparse.ArgumentParser(description="Organize photos and videos by date and location.")
    parser.add_argument("source", type=Path, help="Source directory")
    parser.add_argument("dest", type=Path, help="Destination directory")
    parser.add_argument("--event", type=str, default=None, help="Skip auto-detect and use this event name for all files")
    parser.add_argument("--dry-run", action="store_true", help="Preview without moving files")
    parser.add_argument("--config", type=Path, default=PROJECT_DIR / "config.json", help="Path to config file")
    args = parser.parse_args()

    if not args.source.is_dir():
        print(f"Error: source '{args.source}' is not a directory.", file=sys.stderr)
        sys.exit(1)

    if shutil.which("exiftool") is None:
        print("Error: exiftool was not found. Install it and make sure it is available on PATH.", file=sys.stderr)
        sys.exit(1)

    source = args.source.resolve()
    dest = args.dest.resolve()

    config = load_config(args.config)

    print("Scanning files and reading metadata...")
    files = extract_metadata(source, exclude=dest)

    if not files:
        print("No supported files found.")
        return

    print(f"Found {len(files)} files. Resolving locations...")
    geocoder = Geocoder(cache_path=PROJECT_DIR / ".geocache.json", radius_km=config["geocode_radius_km"])
    files = geocoder.resolve(files)

    print("Clustering into trips...")
    trips = cluster_into_trips(files, config["home_country"], config["trip_gap_days"])

    if args.event:
        for trip in trips:
            trip["event"] = args.event
    elif not args.dry_run:
        trips = confirm_trips(trips)

    print()
    move_files(trips, dest, dry_run=args.dry_run)


if __name__ == "__main__":
    main()
