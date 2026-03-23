#!/usr/bin/env python3
"""
Mian Xiang Moodboard — Movie Poster Downloader
================================================
Downloads ALL available movie posters for each film from TMDB,
organized by the 12 palaces of Chinese physiognomy.

SETUP:
  1. Get a free TMDB API key at https://www.themoviedb.org/settings/api
     (create an account → Settings → API → Request an API Key)
  2. Run:  python3 download_posters.py YOUR_API_KEY
     Or set the env var:  export TMDB_API_KEY=your_key_here
                          python3 download_posters.py

  Requires: Python 3.7+ and the 'requests' library
     pip install requests

OPTIONS:
  --primary-only    Download only the primary poster (1 per film, 60 total)
                    Default behavior downloads ALL available posters per film.
"""

import json
import os
import sys
import time
import requests

# ---------------------------------------------------------------------------
# CONFIG
# ---------------------------------------------------------------------------
TMDB_BASE = "https://api.themoviedb.org/3"
IMAGE_BASE = "https://image.tmdb.org/t/p"
POSTER_SIZE = "w780"  # good quality for moodboards (780px wide)

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
JSON_PATH = os.path.join(SCRIPT_DIR, "mianxiang_movies.json")

# Fallback locations for JSON
if not os.path.exists(JSON_PATH):
    JSON_PATH = os.path.join(SCRIPT_DIR, "..", "mianxiang_movies.json")
if not os.path.exists(JSON_PATH):
    EMBEDDED_DATA = True
else:
    EMBEDDED_DATA = False

# ---------------------------------------------------------------------------
# EMBEDDED FILM DATA (so the script works standalone)
# ---------------------------------------------------------------------------
PALACES = [
    {
        "palace_number": 1, "name": "Life & Destiny Palace",
        "folder": "palace_01_life_destiny",
        "films": [
            {"title": "2001: A Space Odyssey", "year": 1968, "filename": "palace_01_2001_a_space_odyssey.jpg"},
            {"title": "Stalker", "year": 1979, "filename": "palace_01_stalker.jpg"},
            {"title": "Synecdoche, New York", "year": 2008, "filename": "palace_01_synecdoche_new_york.jpg"},
            {"title": "Ikiru", "year": 1952, "filename": "palace_01_ikiru.jpg"},
            {"title": "Tokyo Story", "year": 1953, "filename": "palace_01_tokyo_story.jpg"},
        ]
    },
    {
        "palace_number": 2, "name": "Career & Status Palace",
        "folder": "palace_02_career_status",
        "films": [
            {"title": "There Will Be Blood", "year": 2007, "filename": "palace_02_there_will_be_blood.jpg"},
            {"title": "All About Eve", "year": 1950, "filename": "palace_02_all_about_eve.jpg"},
            {"title": "Sweet Smell of Success", "year": 1957, "filename": "palace_02_sweet_smell_of_success.jpg"},
            {"title": "Guru", "year": 2007, "filename": "palace_02_guru.jpg"},
            {"title": "Hero", "year": 2002, "filename": "palace_02_hero.jpg"},
        ]
    },
    {
        "palace_number": 3, "name": "Wealth Palace",
        "folder": "palace_03_wealth",
        "films": [
            {"title": "Citizen Kane", "year": 1941, "filename": "palace_03_citizen_kane.jpg"},
            {"title": "Wall Street", "year": 1987, "filename": "palace_03_wall_street.jpg"},
            {"title": "Casino", "year": 1995, "filename": "palace_03_casino.jpg"},
            {"title": "Raise the Red Lantern", "year": 1991, "filename": "palace_03_raise_the_red_lantern.jpg"},
            {"title": "Devdas", "year": 2002, "filename": "palace_03_devdas.jpg"},
        ]
    },
    {
        "palace_number": 4, "name": "Marriage & Love Palace",
        "folder": "palace_04_love_marriage",
        "films": [
            {"title": "Eternal Sunshine of the Spotless Mind", "year": 2004, "filename": "palace_04_eternal_sunshine.jpg"},
            {"title": "Before Sunrise", "year": 1995, "filename": "palace_04_before_sunrise.jpg"},
            {"title": "Casablanca", "year": 1942, "filename": "palace_04_casablanca.jpg"},
            {"title": "In the Mood for Love", "year": 2000, "filename": "palace_04_in_the_mood_for_love.jpg"},
            {"title": "Dilwale Dulhania Le Jayenge", "year": 1995, "filename": "palace_04_ddlj.jpg"},
        ]
    },
    {
        "palace_number": 5, "name": "Children Palace",
        "folder": "palace_05_children",
        "films": [
            {"title": "The 400 Blows", "year": 1959, "filename": "palace_05_the_400_blows.jpg"},
            {"title": "Bicycle Thieves", "year": 1948, "filename": "palace_05_bicycle_thieves.jpg"},
            {"title": "Central Station", "year": 1998, "filename": "palace_05_central_station.jpg"},
            {"title": "Pather Panchali", "year": 1955, "filename": "palace_05_pather_panchali.jpg"},
            {"title": "Nobody Knows", "year": 2004, "filename": "palace_05_nobody_knows.jpg"},
        ]
    },
    {
        "palace_number": 6, "name": "Siblings & Social Palace",
        "folder": "palace_06_social_siblings",
        "films": [
            {"title": "Stand By Me", "year": 1986, "filename": "palace_06_stand_by_me.jpg"},
            {"title": "The Royal Tenenbaums", "year": 2001, "filename": "palace_06_the_royal_tenenbaums.jpg"},
            {"title": "Dazed and Confused", "year": 1993, "filename": "palace_06_dazed_and_confused.jpg"},
            {"title": "Dil Chahta Hai", "year": 2001, "filename": "palace_06_dil_chahta_hai.jpg"},
            {"title": "Sholay", "year": 1975, "filename": "palace_06_sholay.jpg"},
        ]
    },
    {
        "palace_number": 7, "name": "Health Palace",
        "folder": "palace_07_health",
        "films": [
            {"title": "The Wrestler", "year": 2008, "filename": "palace_07_the_wrestler.jpg"},
            {"title": "Philadelphia", "year": 1993, "filename": "palace_07_philadelphia.jpg"},
            {"title": "The Diving Bell and the Butterfly", "year": 2007, "filename": "palace_07_the_diving_bell.jpg"},
            {"title": "Anand", "year": 1971, "filename": "palace_07_anand.jpg"},
            {"title": "Departures", "year": 2008, "filename": "palace_07_departures.jpg"},
        ]
    },
    {
        "palace_number": 8, "name": "Travel & Change Palace",
        "folder": "palace_08_travel_change",
        "films": [
            {"title": "The Motorcycle Diaries", "year": 2004, "filename": "palace_08_motorcycle_diaries.jpg"},
            {"title": "Lost in Translation", "year": 2003, "filename": "palace_08_lost_in_translation.jpg"},
            {"title": "Into the Wild", "year": 2007, "filename": "palace_08_into_the_wild.jpg"},
            {"title": "Yi Yi", "year": 2000, "filename": "palace_08_yi_yi.jpg"},
            {"title": "The Darjeeling Limited", "year": 2007, "filename": "palace_08_darjeeling_limited.jpg"},
        ]
    },
    {
        "palace_number": 9, "name": "Support Palace",
        "folder": "palace_09_support",
        "films": [
            {"title": "The Godfather", "year": 1972, "filename": "palace_09_the_godfather.jpg"},
            {"title": "Goodfellas", "year": 1990, "filename": "palace_09_goodfellas.jpg"},
            {"title": "Heat", "year": 1995, "filename": "palace_09_heat.jpg"},
            {"title": "Rang De Basanti", "year": 2006, "filename": "palace_09_rang_de_basanti.jpg"},
            {"title": "A Better Tomorrow", "year": 1986, "filename": "palace_09_a_better_tomorrow.jpg"},
        ]
    },
    {
        "palace_number": 10, "name": "Property Palace",
        "folder": "palace_10_property",
        "films": [
            {"title": "Rebecca", "year": 1940, "filename": "palace_10_rebecca.jpg"},
            {"title": "The Shining", "year": 1980, "filename": "palace_10_the_shining.jpg"},
            {"title": "Gone with the Wind", "year": 1939, "filename": "palace_10_gone_with_the_wind.jpg"},
            {"title": "Spirited Away", "year": 2001, "filename": "palace_10_spirited_away.jpg"},
            {"title": "Mughal-E-Azam", "year": 1960, "filename": "palace_10_mughal_e_azam.jpg"},
        ]
    },
    {
        "palace_number": 11, "name": "Fortune & Happiness Palace",
        "folder": "palace_11_fortune_happiness",
        "films": [
            {"title": "Amélie", "year": 2001, "filename": "palace_11_amelie.jpg"},
            {"title": "Cinema Paradiso", "year": 1988, "filename": "palace_11_cinema_paradiso.jpg"},
            {"title": "Babette's Feast", "year": 1987, "filename": "palace_11_babettes_feast.jpg"},
            {"title": "Shall We Dance?", "year": 1996, "filename": "palace_11_shall_we_dance.jpg"},
            {"title": "3 Idiots", "year": 2009, "filename": "palace_11_3_idiots.jpg"},
        ]
    },
    {
        "palace_number": 12, "name": "Parents Palace",
        "folder": "palace_12_parents",
        "films": [
            {"title": "Ordinary People", "year": 1980, "filename": "palace_12_ordinary_people.jpg"},
            {"title": "Secrets & Lies", "year": 1996, "filename": "palace_12_secrets_and_lies.jpg"},
            {"title": "The Ice Storm", "year": 1997, "filename": "palace_12_the_ice_storm.jpg"},
            {"title": "Mother", "year": 2009, "filename": "palace_12_mother.jpg"},
            {"title": "Deewar", "year": 1975, "filename": "palace_12_deewar.jpg"},
        ]
    },
]


# ---------------------------------------------------------------------------
# HELPERS
# ---------------------------------------------------------------------------
def get_api_key():
    """Get TMDB API key from CLI arg or environment variable."""
    # Filter out flags from args
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if args:
        return args[0]
    key = os.environ.get("TMDB_API_KEY")
    if key:
        return key
    print("ERROR: No TMDB API key provided.")
    print()
    print("Usage:  python3 download_posters.py YOUR_API_KEY")
    print("        python3 download_posters.py YOUR_API_KEY --primary-only")
    print()
    print("   or:  export TMDB_API_KEY=your_key_here")
    print("        python3 download_posters.py")
    print()
    print("Get a free key at: https://www.themoviedb.org/settings/api")
    sys.exit(1)


def search_movie(session, api_key, title, year):
    """Search TMDB for a movie and return its TMDB movie ID."""
    params = {"api_key": api_key, "query": title, "year": year}
    resp = session.get(f"{TMDB_BASE}/search/movie", params=params, timeout=15)
    resp.raise_for_status()
    results = resp.json().get("results", [])

    if not results:
        # Retry without year (helps with foreign films)
        params.pop("year")
        resp = session.get(f"{TMDB_BASE}/search/movie", params=params, timeout=15)
        resp.raise_for_status()
        results = resp.json().get("results", [])

    if not results:
        return None, None

    # Try to match by title + year
    title_lower = title.lower()
    for r in results:
        r_title = r.get("title", "").lower()
        r_orig = r.get("original_title", "").lower()
        r_year = r.get("release_date", "")[:4]
        if (title_lower in r_title or title_lower in r_orig or r_title in title_lower) and r_year == str(year):
            return r.get("id"), r.get("poster_path")

    # Fall back to first result with a poster
    for r in results:
        if r.get("poster_path"):
            return r.get("id"), r["poster_path"]

    return None, None


def get_all_posters(session, api_key, movie_id):
    """Fetch ALL available poster paths for a given movie from TMDB's /images endpoint."""
    params = {"api_key": api_key}
    resp = session.get(f"{TMDB_BASE}/movie/{movie_id}/images", params=params, timeout=15)
    resp.raise_for_status()
    data = resp.json()
    posters = data.get("posters", [])
    # Return poster_path list sorted by vote_average (best rated first)
    posters.sort(key=lambda p: p.get("vote_average", 0), reverse=True)
    return [p["file_path"] for p in posters if p.get("file_path")]


def download_image(session, poster_path, filepath):
    """Download a poster image from TMDB's image CDN."""
    url = f"{IMAGE_BASE}/{POSTER_SIZE}{poster_path}"
    resp = session.get(url, timeout=30)
    resp.raise_for_status()
    if len(resp.content) < 1000:
        return False
    with open(filepath, "wb") as f:
        f.write(resp.content)
    return True


def make_filename(base_filename, index):
    """Generate filename for alternate posters: base.jpg → base_alt_02.jpg, etc."""
    if index == 0:
        return base_filename
    name, ext = os.path.splitext(base_filename)
    return f"{name}_alt_{index:02d}{ext}"


# ---------------------------------------------------------------------------
# MAIN
# ---------------------------------------------------------------------------
def main():
    api_key = get_api_key()
    primary_only = "--primary-only" in sys.argv

    if primary_only:
        print("Mode: PRIMARY poster only (1 per film)")
    else:
        print("Mode: ALL available posters per film")
        print("  (use --primary-only to download just 1 per film)")

    # Load palace data
    if not EMBEDDED_DATA and os.path.exists(JSON_PATH):
        with open(JSON_PATH) as f:
            data = json.load(f)
        palaces = data["palaces"]
    else:
        palaces = PALACES

    # Ensure we're in the moodboard directory
    base_dir = SCRIPT_DIR
    if not os.path.basename(base_dir) == "moodboard":
        base_dir = os.path.join(base_dir, "moodboard")
    if not os.path.exists(base_dir):
        os.makedirs(base_dir)

    session = requests.Session()
    session.headers["User-Agent"] = "MianXiangMoodboard/1.0"

    film_count = 0
    poster_count = 0
    failed = []

    for palace in palaces:
        folder_path = os.path.join(base_dir, palace["folder"])
        os.makedirs(folder_path, exist_ok=True)

        pnum = palace["palace_number"]
        pname = palace["name"]
        print(f"\n{'='*60}")
        print(f"  Palace {pnum}: {pname}")
        print(f"{'='*60}")

        for film in palace["films"]:
            film_count += 1
            title = film["title"]
            year = film["year"]
            base_filename = film["filename"]

            print(f"\n  [{film_count:2d}/60] {title} ({year})")

            try:
                movie_id, primary_poster = search_movie(session, api_key, title, year)

                if not movie_id:
                    print(f"         NOT FOUND on TMDB")
                    failed.append(f"{title} ({year})")
                    continue

                if primary_only:
                    # Just download the primary poster
                    if not primary_poster:
                        print(f"         No poster available")
                        failed.append(f"{title} ({year})")
                        continue
                    filepath = os.path.join(folder_path, base_filename)
                    if os.path.exists(filepath) and os.path.getsize(filepath) > 1000:
                        print(f"         Primary — already exists, skipping")
                        poster_count += 1
                    elif download_image(session, primary_poster, filepath):
                        size_kb = os.path.getsize(filepath) // 1024
                        print(f"         Primary — OK ({size_kb} KB)")
                        poster_count += 1
                    else:
                        print(f"         Primary — FAILED")
                        failed.append(f"{title} ({year})")
                else:
                    # Download ALL posters
                    poster_paths = get_all_posters(session, api_key, movie_id)
                    if not poster_paths:
                        # Fall back to primary poster from search
                        if primary_poster:
                            poster_paths = [primary_poster]
                        else:
                            print(f"         No posters available")
                            failed.append(f"{title} ({year})")
                            continue

                    print(f"         Found {len(poster_paths)} poster(s)")

                    for i, pp in enumerate(poster_paths):
                        fname = make_filename(base_filename, i)
                        filepath = os.path.join(folder_path, fname)

                        if os.path.exists(filepath) and os.path.getsize(filepath) > 1000:
                            print(f"         [{i+1:3d}] {fname} — exists, skipping")
                            poster_count += 1
                            continue

                        if download_image(session, pp, filepath):
                            size_kb = os.path.getsize(filepath) // 1024
                            print(f"         [{i+1:3d}] {fname} — OK ({size_kb} KB)")
                            poster_count += 1
                        else:
                            print(f"         [{i+1:3d}] {fname} — FAILED")

                        time.sleep(0.15)  # gentle rate limiting per image

            except requests.RequestException as e:
                print(f"         ERROR: {e}")
                failed.append(f"{title} ({year})")

            # Rate limiting between films
            time.sleep(0.3)

    # Summary
    print(f"\n\n{'='*60}")
    print(f"  DONE: {poster_count} posters downloaded across {film_count} films")
    if failed:
        print(f"\n  Could not find ({len(failed)}):")
        for f in failed:
            print(f"    - {f}")
    else:
        print("  All films found and posters downloaded!")
    print(f"{'='*60}\n")


if __name__ == "__main__":
    main()
