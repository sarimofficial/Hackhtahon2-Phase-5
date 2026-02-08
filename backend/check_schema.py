import sqlite3
import os

db_path = r'f:\phaselll\backend\todos.db'
if not os.path.exists(db_path):
    print(f"Database not found at {db_path}")
    exit(1)

conn = sqlite3.connect(db_path)
cursor = conn.cursor()
cursor.execute("PRAGMA table_info(tasks)")
columns = cursor.fetchall()
for col in columns:
    print(col)
conn.close()
