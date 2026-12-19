import json
import sys

import requests


API_BASE_URL = "https://api.thesubtitledb.org"

imdb_id = "tt0111161"
content_type = "movie"
Season = 4
Episode = 6
language = "arabic"

languages = {
    "arabic": "ar",
    "english": "en",
}

if language not in languages:
    raise ValueError(f"Unsupported language: {language}")

if content_type not in {"movie", "tv"}:
    raise ValueError(f"Unsupported content type: {content_type}")

params = {
    "lang": languages[language],
    "limit": 30,
    "sort": "cues",
}

if content_type == "tv":
    params["season"] = Season
    params["episode"] = Episode

url = f"{API_BASE_URL}/v1/by-imdb/{imdb_id}"

try:
    response = requests.get(url, params=params, timeout=30)
except requests.RequestException as error:
    print(f"Request failed: {error}")
    sys.exit(1)

print("Status:", response.status_code)

if response.status_code != 200:
    print(response.text)
    sys.exit(1)

try:
    data = response.json()
except ValueError:
    print(response.text)
    sys.exit(1)

title = data.get("title") or {}
subtitle_data = data.get("subtitles") or {}
subtitles = subtitle_data.get("items") or []

if not title.get("name"):
    print("Warning: The API did not map this IMDb ID to a title.")

print(
    f"Found {subtitle_data.get('total', len(subtitles))} subtitles "
    f"for {title.get('name') or imdb_id}; showing {len(subtitles)}"
)

results = [
    {
        "id": subtitle.get("id"),
        "language": subtitle.get("language"),
        "format": subtitle.get("format"),
        "release_name": subtitle.get("release_name"),
        "download_url": subtitle.get("download_url"),
    }
    for subtitle in subtitles
]

print(json.dumps(results, indent=4, ensure_ascii=False))
