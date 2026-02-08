import sqlite3
import os

db_path = r'f:\phaselll\backend\todos.db'
conn = sqlite3.connect(db_path)
cursor = conn.cursor()
cursor.execute("PRAGMA table_info(messages)")
columns = cursor.fetchall()
for col in columns:
    print(col)
conn.close()
