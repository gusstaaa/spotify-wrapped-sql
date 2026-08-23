import sqlite3

conexao = sqlite3.connect("wrapped.db")
cursor = conexao.cursor()

cursor.execute("SELECT COUNT(*) FROM artists")
print("Total de artistas:", cursor.fetchone()[0])

cursor.execute("SELECT COUNT(*) FROM tracks")
print("Total de músicas:", cursor.fetchone()[0])

cursor.execute("SELECT COUNT(*) FROM user_top_artists")
print("Total de linhas em user_top_artists:", cursor.fetchone()[0])

conexao.close()