import sqlite3
from datetime import datetime

import spotipy
from dotenv import load_dotenv
from spotipy.oauth2 import SpotifyOAuth

load_dotenv()

sp = spotipy.Spotify(auth_manager=SpotifyOAuth(
    scope="user-top-read"
))

connection = sqlite3.connect("wrapped.db")
cursor = connection.cursor()

# Clear previous ranking snapshots before inserting new ones, so the tables
# always reflect only the most recent collection run (avoids duplicates
# piling up if this script is run more than once).
cursor.execute("DELETE FROM user_top_artists")
cursor.execute("DELETE FROM user_top_tracks")

# Timestamp for this collection run, e.g. "2026-08-23 14:30:00"
captured_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

time_ranges = ["short_term", "medium_term", "long_term"]

for time_range in time_ranges:
    print(f"Collecting artists ({time_range})...")

    top_artists = sp.current_user_top_artists(limit=20, time_range=time_range)

    for position, artist in enumerate(top_artists["items"], start=1):
        # Insert the artist into the "artists" table (ignored if it already exists)
        cursor.execute("""
            INSERT OR IGNORE INTO artists (id, name)
            VALUES (?, ?)
        """, (artist["id"], artist["name"]))

        # Insert this artist's ranking for this time range
        cursor.execute("""
            INSERT INTO user_top_artists (artist_id, position, time_range, captured_at)
            VALUES (?, ?, ?, ?)
        """, (artist["id"], position, time_range, captured_at))

    print(f"Collecting tracks ({time_range})...")

    top_tracks = sp.current_user_top_tracks(limit=20, time_range=time_range)

    for position, track in enumerate(top_tracks["items"], start=1):
        # Use the track's primary artist (a track can technically have more than one)
        artist_id = track["artists"][0]["id"]
        artist_name = track["artists"][0]["name"]

        # Make sure that artist is also stored in the "artists" table
        cursor.execute("""
            INSERT OR IGNORE INTO artists (id, name)
            VALUES (?, ?)
        """, (artist_id, artist_name))

        # Insert the track into the "tracks" table
        cursor.execute("""
            INSERT OR IGNORE INTO tracks (id, name, duration_ms, album_name, release_date, artist_id)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            track["id"],
            track["name"],
            track["duration_ms"],
            track["album"]["name"],
            track["album"]["release_date"],
            artist_id
        ))

        # Insert this track's ranking for this time range
        cursor.execute("""
            INSERT INTO user_top_tracks (track_id, position, time_range, captured_at)
            VALUES (?, ?, ?, ?)
        """, (track["id"], position, time_range, captured_at))

connection.commit()
connection.close()

print("Data inserted successfully!")