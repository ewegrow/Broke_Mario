
import sqlite3

def init_db():
    conn = sqlite3.connect("scores.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS highscores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            player_name TEXT,
            score INTEGER
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS profile (
            id INTEGER PRIMARY KEY,
            gold INTEGER,
            current_skin TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS unlocked_skins (
            skin_name TEXT PRIMARY KEY
        )
    """)
    

    cursor.execute("SELECT COUNT(*) FROM profile")
    if cursor.fetchone()[0] == 0:
        cursor.execute("INSERT INTO profile (id, gold, current_skin) VALUES (1, 0, 'Робот')")
        cursor.execute("INSERT INTO unlocked_skins (skin_name) VALUES ('Робот')")
        
    conn.commit()
    conn.close()

def save_score(name, score):
    conn = sqlite3.connect("scores.db")
    cursor = conn.cursor()
    cursor.execute("INSERT INTO highscores (player_name, score) VALUES (?, ?)", (name, score))
    conn.commit()
    conn.close()

def get_top_scores(limit=5):
    conn = sqlite3.connect("scores.db")
    cursor = conn.cursor()
    cursor.execute("SELECT player_name, score FROM highscores ORDER BY score DESC LIMIT ?", (limit,))
    rows = cursor.fetchall()
    conn.close()
    return rows

def get_profile():
    conn = sqlite3.connect("scores.db")
    cursor = conn.cursor()
    cursor.execute("SELECT gold, current_skin FROM profile WHERE id = 1")
    res = cursor.fetchone()
    conn.close()
    return res 

def update_profile(gold, current_skin):
    conn = sqlite3.connect("scores.db")
    cursor = conn.cursor()
    cursor.execute("UPDATE profile SET gold = ?, current_skin = ? WHERE id = 1", (gold, current_skin))
    conn.commit()
    conn.close()

def unlock_skin(skin_name):
    conn = sqlite3.connect("scores.db")
    cursor = conn.cursor()
    cursor.execute("INSERT OR IGNORE INTO unlocked_skins (skin_name) VALUES (?)", (skin_name,))
    conn.commit()
    conn.close()

def get_unlocked_skins():
    conn = sqlite3.connect("scores.db")
    cursor = conn.cursor()
    cursor.execute("SELECT skin_name FROM unlocked_skins")
    res = [r[0] for r in cursor.fetchall()]
    conn.close()
    return res
