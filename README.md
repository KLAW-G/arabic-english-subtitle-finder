# Arabic and English Subtitle Finder

Small Python scripts for searching Arabic and English movie and TV subtitles through several subtitle providers.

## Providers

- SubDL
- TheSubtitleDB
- SubSource
- Subs2

## Setup

Install the dependency:

```powershell
python -m pip install -r requirements.txt
```

For SubDL and SubSource, copy `.env.example` to `.env` and enter your API keys there. `.env` is excluded from Git. TheSubtitleDB and Subs2 do not require API keys.

Run a provider script with Python, for example:

```powershell
python Subs2.py
```

Each script's title ID, content type, and language can be changed near the top of that file.
