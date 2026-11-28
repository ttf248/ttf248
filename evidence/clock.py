"""Normalize the ISO timestamps exported from the exercise's camera records."""

from datetime import datetime, timezone


def utc_time(camera_time):
    shot = datetime.fromisoformat(camera_time)
    if shot.utcoffset() is None:
        return None
    return shot.astimezone(timezone.utc).isoformat(timespec="microseconds").replace("+00:00", "Z")
