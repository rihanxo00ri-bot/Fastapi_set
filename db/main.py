import sqlite3

conn = sqlite3.connect('example.db')
cursor= conn.cursor()

#Table creation

cursor.execute(
    """CREATE TABLE IF NOT EXISTS example(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    age INTEGER,
    grade TEXT)"""
)

conn.commit()
print("Table created sucessfuly.")
