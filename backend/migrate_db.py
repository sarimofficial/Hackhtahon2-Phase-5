import sqlite3
import os

db_path = r'f:\phaselll\backend\todos.db'
if not os.path.exists(db_path):
    print(f"Database not found at {db_path}")
    exit(1)

conn = sqlite3.connect(db_path)
cursor = conn.cursor()
try:
    cursor.execute("ALTER TABLE tasks ADD COLUMN tags VARCHAR(500)")
    conn.commit()
    print("Added 'tags' column to 'tasks' table.")
except sqlite3.OperationalError as e:
    print(f"Error: {e}")
finally:
    conn.close()
