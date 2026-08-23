import sqlite3

connection = sqlite3.connect("wrapped.db")
cursor = connection.cursor()


# Query 1: Top 10 all-time favorite artists

print("\n--- Top 10 artists (long_term) ---\n")

cursor.execute("""
    SELECT artists.name, user_top_artists.position
    FROM user_top_artists
    JOIN artists ON user_top_artists.artist_id = artists.id
    WHERE user_top_artists.time_range = 'long_term'
    ORDER BY user_top_artists.position
    LIMIT 10
""")

for name, position in cursor.fetchall():
    print(f"{position}. {name}")



# Query 2: Artist loyalty - how many time ranges each artist appears in

print("\n--- Artist loyalty (number of periods each artist appears in) ---\n")

cursor.execute("""
    SELECT artists.name, COUNT(DISTINCT user_top_artists.time_range) AS periods_count
    FROM user_top_artists
    JOIN artists ON user_top_artists.artist_id = artists.id
    GROUP BY artists.name
    ORDER BY periods_count DESC, artists.name
    LIMIT 15
""")

for name, periods_count in cursor.fetchall():
    print(f"{name}: appears in {periods_count} period(s)")

# Query 3: Artists with more than one track in the top tracks list

print("\n--- Artists with more than one track in top tracks ---\n")

cursor.execute("""
    SELECT artists.name, COUNT(tracks.id) AS tracks_count
    FROM tracks
    JOIN artists ON tracks.artist_id = artists.id
    GROUP BY artists.name
    HAVING COUNT(tracks.id) > 1
    ORDER BY tracks_count DESC
""")

for name, tracks_count in cursor.fetchall():
    print(f"{name}: {tracks_count} tracks in top")

# Query 4: Average track duration per artist (in minutes)

print("\n--- Average track duration per artist (top 10 longest) ---\n")

cursor.execute("""
    SELECT artists.name, ROUND(AVG(tracks.duration_ms) / 60000.0, 2) AS avg_duration_minutes
    FROM tracks
    JOIN artists ON tracks.artist_id = artists.id
    GROUP BY artists.name
    ORDER BY avg_duration_minutes DESC
    LIMIT 10
""")

for name, avg_duration_minutes in cursor.fetchall():
    print(f"{name}: {avg_duration_minutes} min average")


connection.close()