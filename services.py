import sqlite3
from contextlib import closing
from typing import Optional

from fastapi import HTTPException, status

from database import get_db_connection
from schemas import TaskOut
from security import verify_password


def row_to_task(row: sqlite3.Row) -> TaskOut:
    return TaskOut(
        id=row["id"],
        title=row["title"],
        description=row["description"],
        completed=bool(row["completed"]),
        created_at=row["created_at"],
        admin_id=row["admin_id"],
    )


def authenticate_admin(email: str, password: str) -> Optional[sqlite3.Row]:
    with closing(get_db_connection()) as db:
        admin = db.execute(
            "SELECT id, email, parola_hash FROM admins WHERE email = ?",
            (email,),
        ).fetchone()

    if admin is None:
        return None

    if not verify_password(password, admin["parola_hash"]):
        return None

    return admin


def get_owned_task_or_404(task_id: int, admin_id: int) -> sqlite3.Row:
    with closing(get_db_connection()) as db:
        task = db.execute(
            """
            SELECT id, title, description, completed, created_at, admin_id
            FROM tasks
            WHERE id = ? AND admin_id = ?
            """,
            (task_id, admin_id),
        ).fetchone()

    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")

    return task
