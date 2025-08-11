import sqlite3
from werkzeug.security import generate_password_hash

DB = "hotel.db"

def init_db():
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    # جدول المستخدمين
    c.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        full_name TEXT
    );
    ''')

    # جدول السجلات (مثل صفوف الإكسل)
    c.execute('''
    CREATE TABLE IF NOT EXISTS records (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        col1 TEXT,
        col2 TEXT,
        col3 TEXT,
        created_by TEXT,
        created_at TEXT
    );
    ''')

    # جدول السجلّات (Audit log)
    c.execute('''
    CREATE TABLE IF NOT EXISTS audit_log (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        record_id INTEGER,
        action TEXT, -- 'create','update','delete'
        changed_by TEXT,
        changed_at TEXT,
        old_values TEXT,
        new_values TEXT
    );
    ''')

    # أنشئ مستخدم إداري مبدئي: username=admin ، password=admin123
    try:
        pw_hash = generate_password_hash("admin123")
        c.execute("INSERT INTO users (username, password_hash, full_name) VALUES (?, ?, ?)",
                  ("admin", pw_hash, "Administrator"))
    except Exception:
        # ممكن يكون موجود مسبقاً؛ نتجاهل الخطأ
        pass

    conn.commit()
    conn.close()
    print("Database initialized (hotel.db). Default admin/admin123 created (if not existed).")

if __name__ == "__main__":
    init_db()
