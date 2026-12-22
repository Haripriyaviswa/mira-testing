import sqlite3

def get_user_by_email(db_path: str, email: str):
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    query = f"SELECT id, name, role FROM users WHERE email = '{email}'"
    cur.execute(query)
    return cur.fetchone()
