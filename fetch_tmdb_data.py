import csv
import os
import sys
import time
from pathlib import Path
from urllib.parse import quote_plus

import requests

DATA_FILE = Path(__file__).resolve().parent / "data" / "movies.csv"
TMDB_IMG = "https://image.tmdb.org/t/p/w500"
API_KEY = os.environ.get("TMDB_API_KEY")

if not API_KEY:
    print("Brak klucza TMDB_API_KEY.")
    print("1) Utwórz konto na https://www.themoviedb.org/")
    print("2) Wygeneruj API Read Access Token / API key")
    print("3) W PowerShell wpisz:")
    print('   $env:TMDB_API_KEY="TWOJ_KLUCZ"')
    print("4) Uruchom ponownie: python fetch_tmdb_data.py")
    sys.exit(1)

def tmdb_get(url, params):
    params = dict(params)
    params["api_key"] = API_KEY
    r = requests.get(url, params=params, timeout=15)
    r.raise_for_status()
    return r.json()

def search_movie(title, year):
    data = tmdb_get("https://api.themoviedb.org/3/search/movie", {
        "query": title,
        "year": year,
        "language": "en-US",
        "include_adult": "false"
    })
    results = data.get("results", [])
    if not results:
        data = tmdb_get("https://api.themoviedb.org/3/search/movie", {
            "query": title,
            "language": "en-US",
            "include_adult": "false"
        })
        results = data.get("results", [])
    return results[0] if results else None

def details(movie_id):
    return tmdb_get(f"https://api.themoviedb.org/3/movie/{movie_id}", {
        "append_to_response": "videos,credits",
        "language": "en-US"
    })

def pick_trailer(d):
    videos = d.get("videos", {}).get("results", [])
    for v in videos:
        if v.get("site") == "YouTube" and v.get("type") == "Trailer" and v.get("key"):
            return f"https://www.youtube.com/watch?v={v['key']}"
    for v in videos:
        if v.get("site") == "YouTube" and v.get("key"):
            return f"https://www.youtube.com/watch?v={v['key']}"
    return ""

def pick_director(d):
    crew = d.get("credits", {}).get("crew", [])
    for p in crew:
        if p.get("job") == "Director":
            return p.get("name", "Unknown")
    return "Unknown"

with DATA_FILE.open(newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))

updated = []
for idx, row in enumerate(rows, 1):
    title = row["title"]
    year = row.get("year", "")
    try:
        found = search_movie(title, year)
        if not found:
            print(f"[{idx}/{len(rows)}] Brak w TMDB: {title}")
            updated.append(row)
            continue
        d = details(found["id"])
        row["title"] = d.get("title") or title
        row["year"] = (d.get("release_date") or str(year))[:4]
        row["genre"] = "|".join(g["name"] for g in d.get("genres", [])) or row.get("genre", "Drama")
        row["description"] = d.get("overview") or row.get("description", "")
        row["rating"] = round(float(d.get("vote_average") or row.get("rating") or 0), 1)
        if d.get("poster_path"):
            row["poster_url"] = TMDB_IMG + d["poster_path"]
        row["trailer_url"] = pick_trailer(d) or f"https://www.youtube.com/results?search_query={quote_plus(title + ' official trailer')}"
        row["runtime"] = d.get("runtime") or row.get("runtime", 100)
        row["director"] = pick_director(d)
        print(f"[{idx}/{len(rows)}] OK: {row['title']}")
        updated.append(row)
        time.sleep(0.05)
    except Exception as e:
        print(f"[{idx}/{len(rows)}] Błąd: {title}: {e}")
        updated.append(row)

with DATA_FILE.open("w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=["id","title","year","genre","description","rating","poster_url","trailer_url","runtime","director"])
    writer.writeheader()
    writer.writerows(updated)

print("Gotowe. Usuń plik app.db, aby aplikacja załadowała odświeżone dane przy następnym starcie.")
