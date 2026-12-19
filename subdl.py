import json
import os
import sys

import requests
from urllib.parse import urljoin

from config import load_local_env

load_local_env()
api_key = os.getenv("SUBDL_API_KEY")
if not api_key:
    raise SystemExit("Set SUBDL_API_KEY in the local .env file.")

imdb_id = "tt0111161"
content_type = "movie"
Season = 4
Episode = 6
language = "arabic"

languages = {
    "arabic": "AR",
    "english": "EN"
}

params = {
    "api_key": api_key,
    "imdb_id": imdb_id,
    "type": content_type,
    "languages": languages[language],
    "subs_per_page": 30,
    "releases": 1
}

if content_type == "tv":
    params["season_number"] = Season
    params["episode_number"] = Episode

response = requests.get(
    "https://api.subdl.com/api/v1/subtitles",
    params=params,
    timeout=30
)

print("Status:", response.status_code)

if response.status_code == 200:
    data = response.json()

    if data.get("status"):
        subtitles = []

        for subtitle in data.get("subtitles", []):
            subtitles.append({
                "name": subtitle.get("name"),
                "release_name": subtitle.get("release_name"),
                "zip_url": urljoin(
                    "https://dl.subdl.com/",
                    subtitle["url"]
                )
            })

        print(f"Found {len(subtitles)} subtitles")
        print(json.dumps(subtitles, indent=4, ensure_ascii=False))

    else:
        print(data.get("error"))

else:
    print(response.text)