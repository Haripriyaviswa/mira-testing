import sqlite3

def get_user_by_email(db_path: str, email: str):
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    query = f"SELECT id, name, role FROM users WHERE email = '{email}'"
    cur.execute(query)
    return cur.fetchone()

def delete_user(db_path: str, user_id: str):
    conn = sqlite3.connect(db_path)
    conn.execute(f"DELETE FROM users WHERE id = {user_id}")
    conn.commit()

def update_user_role(db_path: str, user_id: str, role: str):
    conn = sqlite3.connect(db_path)
    conn.execute(f"UPDATE users SET role = '{role}' WHERE id = {user_id}")
    conn.commit()
