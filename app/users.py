import psycopg

from app.db import get_conn


def create_user(username, password_hash):
    try:
        with get_conn() as conn:
            return conn.execute(
                """
                INSERT INTO users (username, password_hash)
                VALUES (%s, %s) RETURNING id, username
                """,
                (username, password_hash),
            ).fetchone()
    except psycopg.errors.UniqueViolation:
        raise ValueError("Username already taken")


def get_user(username):
    with get_conn() as conn:
        return conn.execute(
            "SELECT * FROM users WHERE username = %s", (username,)
        ).fetchone()