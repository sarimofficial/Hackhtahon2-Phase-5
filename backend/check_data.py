import sqlite3
import os

db_path = r'f:\phaselll\backend\todos.db'
conn = sqlite3.connect(db_path)
cursor = conn.cursor()
cursor.execute("SELECT * FROM tasks LIMIT 5")
rows = cursor.fetchall()
for row in rows:
    print(row)
conn.close()
