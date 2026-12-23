
import sqlite3

def get_user_by_email(db_path: str, email: str):
    conn = sqlite3.connect(db_path)
    try:
        cur = conn.cursor()

        query = "SELECT id, name, role FROM users WHERE email = ?"
        cur.execute(query, (email,))

        user = cur.fetchone()
        return user

    except sqlite3.Error as e:
        print("Database Error:", e)
        return None

    finally:
        conn.close()


def delete_user(db_path: str, user_id: int):
    conn = sqlite3.connect(db_path)
    try:
        cur = conn.cursor()

        query = "DELETE FROM users WHERE id = ?"
        cur.execute(query, (user_id,))

        conn.commit()

        if cur.rowcount > 0:
            print("User deleted successfully")
        else:
            print("User not found")

    except sqlite3.Error as e:
        conn.rollback()
        print("Database Error:", e)

    finally:
        conn.close()


def update_user_role(db_path: str, user_id: int, role: str):
    conn = sqlite3.connect(db_path)
    try:
        cur = conn.cursor()

        query = "UPDATE users SET role = ? WHERE id = ?"
        cur.execute(query, (role, user_id))

        conn.commit()

        if cur.rowcount > 0:
            print("User role updated successfully")
        else:
            print("User not found")

    except sqlite3.Error as e:
        conn.rollback()
        print("Database Error:", e)

    finally:
        conn.close()
