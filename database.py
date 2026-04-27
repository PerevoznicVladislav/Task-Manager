import sqlite3
from contextlib import closing
from pathlib import Path

from config import ADMIN_EMAIL, ADMIN_PASSWORD, DATABASE_PATH
from security import hash_password


def get_db_connection() -> sqlite3.Connection:
    db = sqlite3.connect(DATABASE_PATH)
    db.row_factory = sqlite3.Row
    return db


def init_db() -> None:
    db_path = Path(DATABASE_PATH)
    if db_path.parent and not db_path.parent.exists():
        db_path.parent.mkdir(parents=True, exist_ok=True)

    with closing(get_db_connection()) as db:
        cursor = db.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS admins (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT NOT NULL UNIQUE,
                parola_hash TEXT NOT NULL
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT NOT NULL DEFAULT '',
                completed INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL,
                admin_id INTEGER NOT NULL,
                FOREIGN KEY (admin_id) REFERENCES admins (id)
            )
            """
        )
        db.commit()

        admin = cursor.execute(
            "SELECT id FROM admins WHERE email = ?",
            (ADMIN_EMAIL,),
        ).fetchone()

        if admin is None:
            cursor.execute(
                "INSERT INTO admins (email, parola_hash) VALUES (?, ?)",
                (ADMIN_EMAIL, hash_password(ADMIN_PASSWORD)),
            )
            db.commit()
