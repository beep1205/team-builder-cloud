import sqlite3

# Connect (this will create database.db inside your project folder if it doesn't exist)
con = sqlite3.connect("database.db")
cur = con.cursor()

# Create players table if not exists
cur.execute("""
CREATE TABLE IF NOT EXISTS players (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    position TEXT NOT NULL,
    skill INTEGER NOT NULL
);
""")

con.commit()
con.close()

print("Database and players table created.")
