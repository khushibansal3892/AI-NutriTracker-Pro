import sqlite3
import hashlib
import pandas as pd

DB_NAME = "nutritracker_pro.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    
    # Users Table with Targets
    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT,
            target_calories REAL DEFAULT 2000,
            target_protein REAL DEFAULT 120,
            target_carbs REAL DEFAULT 250,
            target_fats REAL DEFAULT 65
        )
    ''')
    
    # Auto-add missing columns to users table if upgrading existing database
    try:
        c.execute("ALTER TABLE users ADD COLUMN target_calories REAL DEFAULT 2000")
        c.execute("ALTER TABLE users ADD COLUMN target_protein REAL DEFAULT 120")
        c.execute("ALTER TABLE users ADD COLUMN target_carbs REAL DEFAULT 250")
        c.execute("ALTER TABLE users ADD COLUMN target_fats REAL DEFAULT 65")
    except sqlite3.OperationalError:
        pass  # Columns already exist

    # Food Logs Table
    c.execute('''
        CREATE TABLE IF NOT EXISTS food_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            date TEXT,
            food_name TEXT,
            calories REAL,
            protein REAL,
            carbs REAL,
            fats REAL,
            meal_type TEXT,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    ''')
    
    # Water Logs Table
    c.execute('''
        CREATE TABLE IF NOT EXISTS water_logs (
            user_id INTEGER,
            date TEXT,
            glasses INTEGER,
            PRIMARY KEY (user_id, date),
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    ''')
    conn.commit()
    conn.close()

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def register_user(username, password):
    try:
        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        c.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, hash_password(password)))
        conn.commit()
        conn.close()
        return True
    except sqlite3.IntegrityError:
        return False

def login_user(username, password):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT id, username, target_calories, target_protein, target_carbs, target_fats FROM users WHERE username = ? AND password = ?", (username, hash_password(password)))
    user = c.fetchone()
    conn.close()
    return user

def get_user_targets(user_id):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT target_calories, target_protein, target_carbs, target_fats FROM users WHERE id = ?", (user_id,))
    res = c.fetchone()
    conn.close()
    return res if res else (2000.0, 120.0, 250.0, 65.0)

def update_user_targets(user_id, calories, protein, carbs, fats):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''
        UPDATE users 
        SET target_calories = ?, target_protein = ?, target_carbs = ?, target_fats = ?
        WHERE id = ?
    ''', (calories, protein, carbs, fats, user_id))
    conn.commit()
    conn.close()

def add_food_log(user_id, log_date, food_name, calories, protein, carbs, fats, meal_type):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''
        INSERT INTO food_logs (user_id, date, food_name, calories, protein, carbs, fats, meal_type)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (user_id, log_date, food_name, calories, protein, carbs, fats, meal_type))
    conn.commit()
    conn.close()

def get_logs_by_date(user_id, selected_date):
    conn = sqlite3.connect(DB_NAME)
    df = pd.read_sql_query("SELECT * FROM food_logs WHERE user_id = ? AND date = ?", conn, params=(user_id, selected_date))
    conn.close()
    return df

def delete_log(log_id):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("DELETE FROM food_logs WHERE id = ?", (log_id,))
    conn.commit()
    conn.close()

def get_water(user_id, selected_date):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT glasses FROM water_logs WHERE user_id = ? AND date = ?", (user_id, selected_date))
    res = c.fetchone()
    conn.close()
    return res[0] if res else 0

def update_water(user_id, selected_date, glasses):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("INSERT OR REPLACE INTO water_logs (user_id, date, glasses) VALUES (?, ?, ?)", (user_id, selected_date, glasses))
    conn.commit()
    conn.close()