from datetime import datetime, date


def parse_listened_at(raw_date: str) -> datetime:
    """Convert Last.fm date string to datetime object."""
    return datetime.strptime(raw_date, "%d %b %Y, %H:%M")


def build_date_record(dt: datetime) -> dict:
    """Extract date dimension fields from a datetime."""
    return {
        "full_date":   dt.date(),
        "day_of_week": dt.strftime("%A"),
        "week":        dt.isocalendar()[1],
        "month":       dt.month,
        "month_name":  dt.strftime("%B"),
        "quarter":     (dt.month - 1) // 3 + 1,
        "year":        dt.year,
    }


def normalize_mbid(mbid: str | None) -> str | None:
    """Return None if mbid is empty string or None."""
    if not mbid or mbid.strip() == "":
        return None
    return mbid.strip()


def transform_tracks(raw_tracks: list[dict]) -> list[dict]:
    """
    Transform raw Last.fm track data into structured records
    ready for loading into the star schema.
    """
    transformed = []
    seen = set()

    for raw in raw_tracks:
        try:
            listened_at = parse_listened_at(raw["listened_at"])
        except ValueError:
            print(f"  skipping track with bad date: {raw}")
            continue

        # deduplicate by track + timestamp
        key = (raw["title"], raw["artist"], listened_at)
        if key in seen:
            continue
        seen.add(key)

        transformed.append({
            "title":       raw["title"].strip(),
            "artist":      raw["artist"].strip(),
            "track_mbid":  normalize_mbid(raw.get("track_mbid")),
            "artist_mbid": normalize_mbid(raw.get("artist_mbid")),
            "listened_at": listened_at,
            "date_record": build_date_record(listened_at),
        })

    print(f"Transformed {len(transformed)} tracks ({len(raw_tracks) - len(transformed)} duplicates removed)")
    return transformed