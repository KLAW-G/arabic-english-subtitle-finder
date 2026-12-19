import base64
import binascii
import json
import sys
from urllib.parse import unquote, urlsplit

import requests


API_URL = "https://subs2.wing.st/subtitles"

tmdb_id = "1003596"
content_type = "movie"
language = "arabic"

languages = {
    "arabic": "ar",
    "english": "en",
}


def decode_subtitle_url(url):
    if not url:
        return url

    parsed = urlsplit(url)
    if parsed.hostname != "subs2.wing.st" or not parsed.path.startswith("/sub/"):
        return url

    encoded_url = unquote(parsed.path[len("/sub/"):])
    encoded_url += "=" * (-len(encoded_url) % 4)

    try:
        decoded_url = base64.urlsafe_b64decode(encoded_url).decode("utf-8")
    except (binascii.Error, UnicodeDecodeError, ValueError):
        return url

    decoded = urlsplit(decoded_url)
    if decoded.scheme not in {"http", "https"} or not decoded.netloc:
        return url

    return decoded_url


def markdown_link(url):
    direct_url = decode_subtitle_url(url)
    if not direct_url:
        return None
    return f"[{direct_url}]({direct_url})"


if content_type not in {"movie", "tv"}:
    raise ValueError(f"Unsupported content type: {content_type}")

if language not in {*languages, "all"}:
    raise ValueError(f"Unsupported language: {language}")

params = {
    "type": content_type,
    "tmdb": tmdb_id,
}

try:
    response = requests.get(API_URL, params=params, timeout=30)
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

subtitles = data.get("subtitles", []) if isinstance(data, dict) else []

if language != "all":
    language_code = languages[language]
    subtitles = [
        subtitle
        for subtitle in subtitles
        if subtitle.get("language", "").lower() == language_code
    ]

print(
    f"Found {len(subtitles)} subtitles in the selected language "
    f"(API total: {data.get('total', 0)})"
)

results = [
    {
        "language": subtitle.get("language"),
        "type": subtitle.get("type"),
        "display": subtitle.get("display"),
        "source": subtitle.get("source"),
        "url": markdown_link(subtitle.get("url") or subtitle.get("id")),
    }
    for subtitle in subtitles
]

print(json.dumps(results, indent=4, ensure_ascii=False))
