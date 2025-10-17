import sqlite3
from datetime import datetime

DB_NAME = "lab_inventory.db"

# ----- Initialize the Main DB -----
def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS equipment (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT,
            quantity INTEGER,
            condition TEXT,
            status TEXT,
            last_inspected TEXT,
            image_path TEXT
        )
    ''')
    conn.commit()
    conn.close()
    init_history_table()
    init_lab_usage_table()

# ----- Equipment Management -----
def add_equipment(name, category, quantity, condition, status, last_inspected, image_path):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("""
        INSERT INTO equipment (name, category, quantity, condition, status, last_inspected, image_path)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (name, category, quantity, condition, status, last_inspected, image_path))
    conn.commit()
    conn.close()

def get_equipment():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT id, name, category, quantity, condition, status, last_inspected, image_path FROM equipment")
    data = c.fetchall()
    conn.close()
    return data

def update_status(equip_id, new_status):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("UPDATE equipment SET status = ? WHERE id = ?", (new_status, equip_id))
    conn.commit()
    conn.close()

def delete_equipment(equip_id):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("DELETE FROM equipment WHERE id = ?", (equip_id,))
    conn.commit()
    conn.close()

def renumber_ids():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT name, category, quantity, condition, status, last_inspected, image_path FROM equipment ORDER BY id ASC")
    rows = c.fetchall()
    c.execute("DROP TABLE IF EXISTS equipment")
    c.execute('''
        CREATE TABLE equipment (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT,
            quantity INTEGER,
            condition TEXT,
            status TEXT,
            last_inspected TEXT,
            image_path TEXT
        )
    ''')
    for row in rows:
        c.execute("""
            INSERT INTO equipment (name, category, quantity, condition, status, last_inspected, image_path)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, row)
    conn.commit()
    conn.close()

# ----- History Logging -----
def init_history_table():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user TEXT,
            action TEXT,
            details TEXT,
            timestamp TEXT
        )
    ''')
    conn.commit()
    conn.close()

def log_action(user, action, details):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    c.execute("INSERT INTO history (user, action, details, timestamp) VALUES (?, ?, ?, ?)",
              (user, action, details, timestamp))
    conn.commit()
    conn.close()

def get_history():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT user, action, details, timestamp FROM history ORDER BY id DESC")
    rows = c.fetchall()
    conn.close()
    return rows

# ----- Lab Usage Log Table -----
def init_lab_usage_table():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS lab_usage (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user TEXT,
            grade TEXT,
            section TEXT,
            teacher TEXT,
            date_used TEXT,
            borrowed INTEGER,
            returned INTEGER,
            timestamp TEXT
        )
    ''')
    conn.commit()
    conn.close()

def log_lab_usage(user, grade, section, teacher, date_used, borrowed=False, returned=False):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    c.execute("""
        INSERT INTO lab_usage (user, grade, section, teacher, date_used, borrowed, returned, timestamp)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (user, grade, section, teacher, date_used, int(borrowed), int(returned), timestamp))
    conn.commit()
    conn.close()

def get_lab_usage_history():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT id, user, grade, section, teacher, date_used, borrowed, returned, timestamp FROM lab_usage ORDER BY id DESC")
    rows = c.fetchall()
    conn.close()
    return rows

def update_lab_usage(entry_id, grade, section, teacher, date_used, borrowed=False, returned=False):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("""
        UPDATE lab_usage 
        SET grade=?, section=?, teacher=?, date_used=?, borrowed=?, returned=? 
        WHERE id=?
    """, (grade, section, teacher, date_used, int(borrowed), int(returned), entry_id))
    conn.commit()
    conn.close()

def delete_lab_usage(entry_id):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("DELETE FROM lab_usage WHERE id=?", (entry_id,))
    conn.commit()
    conn.close()
