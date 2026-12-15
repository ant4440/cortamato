"""Shared profile-photo storage paths and resolution."""

from pathlib import Path


PROFILE_PHOTOS_DIRECTORY = Path.home() / ".cortamato" / "profile_photos"


def profile_photo_source(photo_path: str | None) -> str | None:
    if not photo_path:
        return None
    path = Path(photo_path)
    if not path.is_absolute():
        path = PROFILE_PHOTOS_DIRECTORY / path.name
    return str(path) if path.is_file() else None
