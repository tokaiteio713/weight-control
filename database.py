"""
SQLite 数据库初始化与连接管理
"""
import sqlite3
import os

DB_DIR = os.path.join(os.path.dirname(__file__), "data")
DB_PATH = os.path.join(DB_DIR, "weight_control.db")


def get_db() -> sqlite3.Connection:
    """获取数据库连接"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def init_db():
    """初始化数据库表结构"""
    os.makedirs(DB_DIR, exist_ok=True)
    conn = get_db()
    cursor = conn.cursor()

    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS weight_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date DATE NOT NULL,
            weight REAL NOT NULL,
            note TEXT DEFAULT '',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS user_settings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            height REAL,
            target_weight REAL,
            daily_calorie_target INTEGER,
            activity_level TEXT DEFAULT 'moderate',
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS custom_foods (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            calories_per_100g REAL NOT NULL,
            protein_per_100g REAL DEFAULT 0,
            fat_per_100g REAL DEFAULT 0,
            carbs_per_100g REAL DEFAULT 0,
            category TEXT DEFAULT 'other'
        );

        CREATE TABLE IF NOT EXISTS meal_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date DATE NOT NULL,
            meal_type TEXT NOT NULL,
            food_name TEXT NOT NULL,
            amount REAL NOT NULL,
            calories REAL NOT NULL,
            protein REAL DEFAULT 0,
            fat REAL DEFAULT 0,
            carbs REAL DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS workout_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date DATE NOT NULL,
            exercise_type TEXT NOT NULL,
            duration INTEGER NOT NULL,
            intensity TEXT DEFAULT 'moderate',
            calories_burned REAL NOT NULL,
            note TEXT DEFAULT '',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """)

    # 插入默认用户设置（如果不存在）
    existing = cursor.execute("SELECT COUNT(*) FROM user_settings").fetchone()[0]
    if existing == 0:
        cursor.execute(
            "INSERT INTO user_settings (height, target_weight, daily_calorie_target, activity_level) "
            "VALUES (NULL, NULL, 2000, 'moderate')"
        )

    conn.commit()
    conn.close()
