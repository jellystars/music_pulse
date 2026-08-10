import requests
import os
from dotenv import load_dotenv

load_dotenv()

API_KEY   = os.getenv("LASTFM_API_KEY")
USERNAME  = os.getenv("LASTFM_USERNAME")
BASE_URL  = "http://ws.audioscrobbler.com/2.0/"


def get_recent_tracks(limit: int = 200, page: int = 1) -> list[dict]:
    """Fetch recent scrobbles from Last.fm."""
    params = {
        "method":  "user.getrecenttracks",
        "user":    USERNAME,
        "api_key": API_KEY,
        "format":  "json",
        "limit":   limit,
        "page":    page,
    }

    response = requests.get(BASE_URL, params=params)
    response.raise_for_status()

    data   = response.json()
    tracks = data["recenttracks"]["track"]

    cleaned = []
    for track in tracks:
        # skip currently playing track (has no timestamp)
        if "@attr" in track and track["@attr"].get("nowplaying"):
            continue

        cleaned.append({
            "title":       track["name"],
            "artist":      track["artist"]["#text"],
            "track_mbid":  track["mbid"] or None,
            "artist_mbid": track["artist"]["mbid"] or None,
            "listened_at": track["date"]["#text"],
        })

    return cleaned


def get_total_pages(limit: int = 200) -> int:
    """Get total number of pages available for pagination."""
    params = {
        "method":  "user.getrecenttracks",
        "user":    USERNAME,
        "api_key": API_KEY,
        "format":  "json",
        "limit":   limit,
        "page":    1,
    }

    response = requests.get(BASE_URL, params=params)
    response.raise_for_status()

    data = response.json()
    return int(data["recenttracks"]["@attr"]["totalPages"])


def extract_all_tracks(max_pages: int = 5) -> list[dict]:
    """
    Pull multiple pages of listening history.
    max_pages=5 gives ~1000 tracks which is plenty to start.
    """
    all_tracks = []
    total_pages = get_total_pages()
    pages_to_fetch = min(max_pages, total_pages)

    print(f"Fetching {pages_to_fetch} pages of listening history...")

    for page in range(1, pages_to_fetch + 1):
        print(f"  extracting page {page}/{pages_to_fetch}")
        tracks = get_recent_tracks(page=page)
        all_tracks.extend(tracks)

    print(f"Extracted {len(all_tracks)} tracks total")
    return all_tracks