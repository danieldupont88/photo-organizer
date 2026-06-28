# photo-organizer

Organize photos and videos into `YYYY/YYYY-MM/` or `YYYY/YYYY-MM Event Name/` folders using EXIF metadata.

## Requirements

- Python 3.10+
- [`exiftool`](https://exiftool.org/) — used to read EXIF dates

```bash
brew install exiftool   # macOS
sudo apt install libimage-exiftool-perl   # Ubuntu/Debian
```

## Usage

```bash
# Basic — organize by date only
python organize.py /path/to/source /path/to/dest

# With event name
python organize.py /path/to/source /path/to/dest --event "Italy Vacation"

# Preview without moving anything
python organize.py /path/to/source /path/to/dest --dry-run
python organize.py /path/to/source /path/to/dest --event "Italy Vacation" --dry-run
```

## Output structure

```
dest/
  2024/
    2024-06/
    2024-08 Italy Vacation/
  2025/
    2025-12/
```

## Behavior

| Scenario | Behavior |
|---|---|
| File with EXIF date | Uses `DateTimeOriginal` or `CreateDate` |
| File without EXIF | Falls back to file modification date |
| Duplicate filename | Renames with suffix: `photo_1.jpg`, `photo_2.jpg` |
| Unsupported file type | Skipped |

## Supported formats

Photos: `jpg`, `jpeg`, `png`, `gif`, `bmp`, `tiff`, `heic`, `heif`, `webp`, `raw`, `cr2`, `cr3`, `nef`, `arw`, `dng`, `orf`, `rw2`

Videos: `mp4`, `mov`, `avi`, `mkv`, `m4v`, `3gp`, `wmv`, `mts`, `m2ts`
