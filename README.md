# Spotify Wrapped Clone — SQL & Data Modeling Practice

A small backend project that replicates the core idea behind Spotify Wrapped: pulling a user's listening data from the Spotify Web API, modeling it in a relational database, and answering questions about listening habits with SQL.

This project was built primarily to **practice relational database design and SQL** (JOINs, aggregate functions, GROUP BY/HAVING, subqueries) rather than to be a production-ready, publicly usable app — see [Known limitations](#known-limitations) below for why.

## Overview

The pipeline works in four stages:

1. **Ingestion** — Authenticate with the Spotify Web API (via [spotipy](https://spotipy.readthedocs.io/)) and fetch the user's top artists and top tracks across three time ranges (`short_term`, `medium_term`, `long_term`).
2. **Storage** — Persist the raw results into a normalized SQLite database.
3. **Transformation** — Clean and structure the JSON responses into relational tables, linked by foreign keys.
4. **Analysis** — Run SQL queries to answer questions like "who are my most loyal artists?" or "which artists have the most tracks in my top list?"

## Tech stack

- **Python 3** — orchestrates the whole pipeline
- **[spotipy](https://spotipy.readthedocs.io/)** — Python wrapper for the Spotify Web API, handles OAuth
- **SQLite** — lightweight, file-based relational database
- **python-dotenv** — loads API credentials from a local `.env` file (never committed)

## Data model

The database has four tables. `artists` and `tracks` store the entities themselves; `user_top_artists` and `user_top_tracks` store **ranking snapshots** (an artist/track's position at a given collection time), which allows tracking how someone's taste changes across periods.

```mermaid
erDiagram
    ARTISTS ||--o{ TRACKS : "has"
    ARTISTS ||--o{ USER_TOP_ARTISTS : "ranked in"
    TRACKS ||--o{ USER_TOP_TRACKS : "ranked in"

    ARTISTS {
        TEXT id PK
        TEXT name
    }
    TRACKS {
        TEXT id PK
        TEXT name
        INTEGER duration_ms
        TEXT album_name
        TEXT release_date
        TEXT artist_id FK
    }
    USER_TOP_ARTISTS {
        TEXT artist_id FK
        INTEGER position
        TEXT time_range
        TEXT captured_at
    }
    USER_TOP_TRACKS {
        TEXT track_id FK
        INTEGER position
        TEXT time_range
        TEXT captured_at
    }
```

**Design notes:**

- `artists` and `tracks` use the Spotify-provided ID as the primary key, and are populated with `INSERT OR IGNORE` — an artist/track is only stored once, even if it appears in multiple ranking snapshots.
- `user_top_artists` / `user_top_tracks` intentionally have **no primary key**: they represent repeatable snapshots over time (`captured_at`), so the same artist can legitimately appear multiple times across different collection runs or time ranges.
- Splitting "entity" data (artist/track info) from "ranking" data (position at a point in time) avoids duplicating artist/track details on every snapshot, and makes it possible to compare rankings across periods with a self-join (see Query 3 below, if included).

## Highlighted queries

### 1. Top 10 all-time favorite artists

```sql
SELECT artists.name, user_top_artists.position
FROM user_top_artists
JOIN artists ON user_top_artists.artist_id = artists.id
WHERE user_top_artists.time_range = 'long_term'
ORDER BY user_top_artists.position
LIMIT 10
```

Joins the ranking table with the artists table to translate raw artist IDs into readable names, filtered to the `long_term` snapshot.

**Example output:**

```
--- Top 10 artists (long_term) ---

1. Nirvana
2. Pearl Jam
3. The Jins
4. Deftones
5. Guns N' Roses
6. Arctic Monkeys
7. Linkin Park
8. 1nonly
9. Ruas Mc
10. 4KGuto
```

### 2. Artist loyalty — how many periods each artist appears in

```sql
SELECT artists.name, COUNT(DISTINCT user_top_artists.time_range) AS periods_count
FROM user_top_artists
JOIN artists ON user_top_artists.artist_id = artists.id
GROUP BY artists.name
ORDER BY periods_count DESC, artists.name
LIMIT 15
```

Groups rankings by artist and counts how many distinct time ranges (`short_term`, `medium_term`, `long_term`) they show up in — a proxy for how consistently the user listens to them over time, versus a recent discovery.

**Example output:**

```
--- Artist loyalty (number of periods each artist appears in) ---

Eagles: appears in 3 period(s)
Alice In Chains: appears in 3 period(s)
Arctic Monkeys: appears in 3 period(s)
Deftones: appears in 3 period(s)
Guns N' Roses: appears in 3 period(s)
Linkin Park: appears in 3 period(s)
Nirvana: appears in 3 period(s)
Pearl Jam: appears in 3 period(s)
Red Hot Chili Peppers: appears in 3 period(s)
The Jins: appears in 3 period(s)
1nonly: appears in 2 period(s)
Aberdeen is Dead: appears in 2 period(s)
Charlie Brown Jr.: appears in 2 period(s)
Eminem: appears in 2 period(s)
Foo Fighters: appears in 2 period(s)
```

### 3. Artists with more than one track in the top tracks list

```sql
SELECT artists.name, COUNT(tracks.id) AS tracks_count
FROM tracks
JOIN artists ON tracks.artist_id = artists.id
GROUP BY artists.name
HAVING COUNT(tracks.id) > 1
ORDER BY tracks_count DESC
```

Uses `HAVING` (rather than `WHERE`) to filter on an aggregated value — `COUNT(tracks.id)` only exists after grouping, so it can't be filtered before the grouping happens.

**Example output:**

```
--- Artists with more than one track in top tracks ---

Pearl Jam: 10 tracks in top
Deftones: 5 tracks in top
The Jins: 4 tracks in top
Guns N' Roses: 4 tracks in top
System Of A Down: 2 tracks in top
Linkin Park: 2 tracks in top
Alice In Chains: 2 tracks in top
```

### 4. Average track duration per artist

```sql
SELECT artists.name, ROUND(AVG(tracks.duration_ms) / 60000.0, 2) AS avg_duration_minutes
FROM tracks
JOIN artists ON tracks.artist_id = artists.id
GROUP BY artists.name
ORDER BY avg_duration_minutes DESC
LIMIT 10
```

Converts duration from milliseconds to minutes and averages it per artist, demonstrating an aggregate function beyond `COUNT`.

**Example output:**

```
--- Average track duration per artist (top 10 longest) ---

Guns N' Roses: 6.61 min average
Stone Temple Pilots: 5.23 min average
Blue Öyster Cult: 5.14 min average
Pearl Jam: 4.6 min average
Alice In Chains: 4.57 min average
Red Hot Chili Peppers: 4.41 min average
Deftones: 4.15 min average
The Jins: 4.08 min average
Foo Fighters: 3.92 min average
DJ Shadow: 3.88 min average
```

## Project structure

```
.
├── create_database.py     # Creates the SQLite schema (4 tables)
├── insert_data.py         # Authenticates with Spotify API and populates the database
├── check_data.py          # Sanity-check row counts per table
├── queries.py             # The 4 highlighted analysis queries
├── sample_data/
│   └── wrapped_sample.db  # Sample database so you can inspect the data without an API key
├── requirements.txt
├── .gitignore
└── README.md
```

## Running it yourself

> **Note:** this requires your own Spotify Developer app and access approval — see [Known limitations](#known-limitations).

1. Clone the repo and install dependencies:
   ```
   pip install -r requirements.txt
   ```
2. Create a `.env` file in the project root with your Spotify app credentials:
   ```
   SPOTIPY_CLIENT_ID=your_client_id
   SPOTIPY_CLIENT_SECRET=your_client_secret
   SPOTIPY_REDIRECT_URI=http://localhost:8888/callback
   ```
3. Run the pipeline in order:
   ```
   python create_database.py
   python insert_data.py
   python queries.py
   ```

If you just want to explore the data structure without running anything, open `sample_data/wrapped_sample.db` with a tool like [DB Browser for SQLite](https://sqlitebrowser.org/).

## Known limitations

The Spotify Web API restricts several fields (like `genres`, `popularity`, and `followers`) for apps that haven't been granted "Extended Quota Mode" — a manual approval process from Spotify intended for apps with real, external users. Because of this, and because Spotify apps in development mode only allow a small number of manually-added users to authenticate, this project isn't set up as a public tool that any visitor could log into with their own Spotify account. It's meant to be explored as a code/database sample rather than run live by a recruiter.

## What I practiced

- Relational schema design (primary keys, foreign keys, normalization)
- SQL: `JOIN`, `GROUP BY`, `HAVING`, aggregate functions (`COUNT`, `AVG`), `ORDER BY`, subqueries
- Consuming a real REST API with OAuth authentication
- Parsing and structuring nested JSON into relational tables
- Basic project hygiene: `.gitignore`
