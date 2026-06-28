# photo-organizer

Organize photos and videos into `YYYY/YYYY-MM/` or `YYYY/YYYY-MM Event Name/` folders.

Automatically detects trips by reading GPS coordinates from EXIF metadata, reverse geocoding to country level, and clustering photos by country and date proximity. Prompts you to confirm or rename suggested event names before moving anything.

## Requirements

- Python 3.10+
- [`exiftool`](https://exiftool.org/)

```bash
brew install exiftool          # macOS
sudo apt install libimage-exiftool-perl  # Ubuntu/Debian
```

No third-party Python packages required — uses only the standard library.

## Setup

Copy and edit the config:

```bash
cp config.json my-config.json  # optional, defaults work out of the box
```

`config.json` options:

| Key | Default | Description |
|---|---|---|
| `home_country` | `"Germany"` | Photos taken here get no event name |
| `trip_gap_days` | `3` | Max days between photos to consider them the same trip |
| `geocode_radius_km` | `7.5` | Reuse cached geocode result if coordinates are within this radius |

## Usage

```bash
# Auto-detect trips, prompt for event names
python organize.py /path/to/source /path/to/dest

# Preview without moving anything
python organize.py /path/to/source /path/to/dest --dry-run

# Skip auto-detect, use a fixed event name for all files
python organize.py /path/to/source /path/to/dest --event "Italy Vacation"

# Use a custom config file
python organize.py /path/to/source /path/to/dest --config my-config.json
```

## Interactive prompt

When trips are detected outside your home country, you'll see:

```
Detected 2 trip(s) outside home country:

  Trip 1: Italy  |  2024-06-10 → 2024-06-18  |  143 file(s)
  Suggested name: "Italy June"
  Accept, or type a new name (Enter to accept, '-' for no event name): Florence Trip

  Trip 2: Japan  |  2024-11-01 → 2024-11-10  |  87 file(s)
  Suggested name: "Japan November"
  Accept, or type a new name (Enter to accept, '-' for no event name): 
```

Press **Enter** to accept the suggestion, type a new name to override, or `-` to use no event name (date-only folder).

## Output structure

```
dest/
  2024/
    2024-06 Florence Trip/
    2024-11 Japan November/
  2025/
    2025-03/
```

## Behavior

| Scenario | Behavior |
|---|---|
| Photo with GPS, abroad | Clustered into a trip, event name suggested |
| Photo with GPS, home country | Date-only folder |
| Photo without GPS | Assigned to nearest date-overlapping trip; date-only if none |
| No EXIF date | Falls back to file modification date |
| Duplicate filename | Renamed with suffix: `photo_1.jpg`, `photo_2.jpg` |
| Unsupported file type | Skipped |

## GPS geocoding cache

Reverse geocode results are cached in `.geocache.json` next to the script. Coordinates within `geocode_radius_km` of a cached point reuse the cached country — no API call is made. This keeps Nominatim (OpenStreetMap) rate limits in check and makes re-runs fast.

## Supported formats

**Photos:** `jpg`, `jpeg`, `png`, `gif`, `bmp`, `tiff`, `heic`, `heif`, `webp`, `raw`, `cr2`, `cr3`, `nef`, `arw`, `dng`, `orf`, `rw2`

**Videos:** `mp4`, `mov`, `avi`, `mkv`, `m4v`, `3gp`, `wmv`, `mts`, `m2ts`
