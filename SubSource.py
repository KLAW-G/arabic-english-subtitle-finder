import json
import os
import re
import sys

import requests

from config import load_local_env

load_local_env()

API_BASE_URL = "https://api.subsource.net/api/v1"
API_KEY = os.getenv("SUBSOURCE_API_KEY")
if not API_KEY:
    raise SystemExit("Set SUBSOURCE_API_KEY in the local .env file.")

imdb_id = "tt0111161"
content_type = "movie"
Season = 4
Episode = 6
language = "arabic"

languages = {
    "arabic": "arabic",
    "english": "english",
}


def get_json(endpoint, params=None):
    try:
        response = requests.get(
            f"{API_BASE_URL}{endpoint}",
            headers={"X-API-Key": API_KEY},
            params=params,
            timeout=30,
        )
    except requests.RequestException as error:
        print(f"Request failed: {error}")
        sys.exit(1)

    print(f"Status ({endpoint}):", response.status_code)

    if response.status_code != 200:
        print(response.text)
        sys.exit(1)

    try:
        data = response.json()
    except ValueError:
        print(response.text)
        sys.exit(1)

    if isinstance(data, dict) and data.get("success") is False:
        print(json.dumps(data, indent=4, ensure_ascii=False))
        sys.exit(1)

    return data


def get_records(data):
    if isinstance(data, list):
        return data

    if isinstance(data, dict):
        for key in ("data", "movies", "subtitles", "results", "items"):
            value = data.get(key)
            if isinstance(value, list):
                return value
            if isinstance(value, dict):
                records = get_records(value)
                if records:
                    return records

        if "movieId" in data or "subtitleId" in data:
            return [data]

    return []


def get_season_number(movie):
    for key in ("season", "seasonNumber", "season_number"):
        value = movie.get(key)
        if value is not None:
            match = re.search(r"\d+", str(value))
            if match:
                return int(match.group())
    return None


if language not in languages:
    raise ValueError(f"Unsupported language: {language}")

if content_type not in {"movie", "tv"}:
    raise ValueError(f"Unsupported content type: {content_type}")

movie_search = get_json(
    "/movies/search",
    params={"searchType": "imdb", "imdb": imdb_id},
)
movies = get_records(movie_search)

if content_type == "tv":
    movies = [movie for movie in movies if get_season_number(movie) == Season]

if not movies:
    print("No matching movie or season was found.")
    if content_type == "tv":
        print("Available search results:")
        print(json.dumps(get_records(movie_search), indent=4, ensure_ascii=False))
    sys.exit(0)

movie = movies[0]
movie_id = movie.get("movieId", movie.get("id"))

if movie_id is None:
    print("The movie search response did not include a movieId:")
    print(json.dumps(movie_search, indent=4, ensure_ascii=False))
    sys.exit(1)

subtitle_data = get_json(
    "/subtitles",
    params={
        "movieId": movie_id,
        "language": languages[language],
        "sort": "newest",
        "page": 1,
        "limit": 30,
    },
)
subtitles = get_records(subtitle_data)

print(
    f"Found {len(subtitles)} subtitles for "
    f"{movie.get('title') or imdb_id}"
)
if content_type == "tv":
    print(
        f"Season {Season}; the API returns season-level results, "
        f"so match episode {Episode} using the release information."
    )

results = []
for subtitle in subtitles:
    subtitle_id = subtitle.get("subtitleId", subtitle.get("id"))
    results.append(
        {
            "id": subtitle_id,
            "language": subtitle.get("language"),
            "release_info": subtitle.get("releaseInfo"),
            "commentary": subtitle.get("commentary"),
            "hearing_impaired": subtitle.get("hearingImpaired"),
            "foreign_parts": subtitle.get("foreignParts"),
            "production_type": subtitle.get("productionType"),
            "release_type": subtitle.get("releaseType"),
            "downloads": subtitle.get("downloads"),
            "download_url": (
                f"{API_BASE_URL}/subtitles/{subtitle_id}/download"
                if subtitle_id is not None
                else None
            ),
        }
    )

print(json.dumps(results, indent=4, ensure_ascii=False))
