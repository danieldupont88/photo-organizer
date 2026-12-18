import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from metadata import extract_metadata


class ExtractMetadataTests(unittest.TestCase):
    def test_excludes_destination_and_its_descendants(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            source = root / "source"
            destination = source / "organized"
            destination.mkdir(parents=True)
            (source / "photo.jpg").touch()
            (destination / "already-organized.jpg").touch()

            with patch("metadata._read", side_effect=lambda path: {"path": path}) as read:
                files = extract_metadata(source, exclude=destination)

            self.assertEqual([source / "photo.jpg"], [item["path"] for item in files])
            read.assert_called_once_with(source / "photo.jpg")

    def test_does_not_exclude_sibling_with_matching_prefix(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            source = root / "source"
            destination = root / "source-organized"
            source.mkdir()
            destination.mkdir()
            (source / "photo.jpg").touch()

            with patch("metadata._read", side_effect=lambda path: {"path": path}):
                files = extract_metadata(source, exclude=destination)

            self.assertEqual([source / "photo.jpg"], [item["path"] for item in files])


if __name__ == "__main__":
    unittest.main()
