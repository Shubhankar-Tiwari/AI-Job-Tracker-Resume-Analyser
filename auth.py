from werkzeug.security import generate_password_hash, check_password_hash
from database import get_db

def register_user(email, password):
    conn = get_db()
    cur = conn.cursor()

    hashed_password = generate_password_hash(password)

    cur.execute(
        "INSERT INTO users (email, password) VALUES (?, ?)",
        (email, hashed_password)
    )

    conn.commit()
    conn.close()

def login_user(email, password):
    conn = get_db()
    cur = conn.cursor()

    cur.execute(
        "SELECT id, password FROM users WHERE email = ?",
        (email,)
    )

    user = cur.fetchone()
    conn.close()

    if user is None:
        return None

    user_id, hashed_password = user

    if check_password_hash(hashed_password, password):
        return user_id

    return None
