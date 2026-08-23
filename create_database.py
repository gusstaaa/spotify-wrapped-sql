import sqlite3
 
# Connect to the database (creates the file automatically if it doesn't exist yet)
connection = sqlite3.connect("wrapped.db")
 
# The cursor is the object used to execute SQL commands within this connection
cursor = connection.cursor()
 
# Artists table
cursor.execute("""
CREATE TABLE IF NOT EXISTS artists (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL
)
""")
 
# Tracks table
cursor.execute("""
CREATE TABLE IF NOT EXISTS tracks (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    duration_ms INTEGER,
    album_name TEXT,
    release_date TEXT,
    artist_id TEXT,
    FOREIGN KEY (artist_id) REFERENCES artists(id)
)
""")
 
# Top artists ranking table (one row per artist, per collection period)
cursor.execute("""
CREATE TABLE IF NOT EXISTS user_top_artists (
    artist_id TEXT,
    position INTEGER,
    time_range TEXT,
    captured_at TEXT,
    FOREIGN KEY (artist_id) REFERENCES artists(id)
)
""")
 
# Top tracks ranking table (one row per track, per collection period)
cursor.execute("""
CREATE TABLE IF NOT EXISTS user_top_tracks (
    track_id TEXT,
    position INTEGER,
    time_range TEXT,
    captured_at TEXT,
    FOREIGN KEY (track_id) REFERENCES tracks(id)
)
""")
 
# Save (actually write the changes to the file)
connection.commit()
 
# Close the connection
connection.close()
 
print("Database created successfully!")