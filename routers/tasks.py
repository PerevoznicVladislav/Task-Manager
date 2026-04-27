from contextlib import closing
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status

from database import get_db_connection
from dependencies import get_current_admin
from schemas import AdminOut, TaskCompleteUpdate, TaskCreate, TaskOut, TaskUpdate
from services import get_owned_task_or_404, row_to_task


router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.get("", response_model=list[TaskOut], status_code=status.HTTP_200_OK)
def list_tasks(current_admin: AdminOut = Depends(get_current_admin)) -> list[TaskOut]:
    with closing(get_db_connection()) as db:
        rows = db.execute(
            """
            SELECT id, title, description, completed, created_at, admin_id
            FROM tasks
            WHERE admin_id = ?
            ORDER BY datetime(created_at) DESC, id DESC
            """,
            (current_admin.id,),
        ).fetchall()

    return [row_to_task(row) for row in rows]


@router.get("/{task_id}", response_model=TaskOut, status_code=status.HTTP_200_OK)
def get_task(task_id: int, current_admin: AdminOut = Depends(get_current_admin)) -> TaskOut:
    row = get_owned_task_or_404(task_id, current_admin.id)
    return row_to_task(row)


@router.post("", response_model=TaskOut, status_code=status.HTTP_201_CREATED)
def create_task(task: TaskCreate, current_admin: AdminOut = Depends(get_current_admin)) -> TaskOut:
    clean_title = task.title.strip()
    clean_description = task.description.strip()

    if not clean_title:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Title cannot be empty")

    created_at = datetime.now(timezone.utc).isoformat()

    with closing(get_db_connection()) as db:
        cursor = db.cursor()
        cursor.execute(
            """
            INSERT INTO tasks (title, description, completed, created_at, admin_id)
            VALUES (?, ?, ?, ?, ?)
            """,
            (clean_title, clean_description, 0, created_at, current_admin.id),
        )
        db.commit()
        new_task_id = cursor.lastrowid

        row = db.execute(
            """
            SELECT id, title, description, completed, created_at, admin_id
            FROM tasks
            WHERE id = ? AND admin_id = ?
            """,
            (new_task_id, current_admin.id),
        ).fetchone()

    return row_to_task(row)


@router.put("/{task_id}", response_model=TaskOut, status_code=status.HTTP_200_OK)
def update_task(
    task_id: int,
    task: TaskUpdate,
    current_admin: AdminOut = Depends(get_current_admin),
) -> TaskOut:
    clean_title = task.title.strip()
    clean_description = task.description.strip()

    if not clean_title:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Title cannot be empty")

    get_owned_task_or_404(task_id, current_admin.id)

    with closing(get_db_connection()) as db:
        db.execute(
            """
            UPDATE tasks
            SET title = ?, description = ?, completed = ?
            WHERE id = ? AND admin_id = ?
            """,
            (clean_title, clean_description, int(task.completed), task_id, current_admin.id),
        )
        db.commit()
        row = db.execute(
            """
            SELECT id, title, description, completed, created_at, admin_id
            FROM tasks
            WHERE id = ? AND admin_id = ?
            """,
            (task_id, current_admin.id),
        ).fetchone()

    return row_to_task(row)


@router.patch("/{task_id}/complete", response_model=TaskOut, status_code=status.HTTP_200_OK)
def complete_task(
    task_id: int,
    payload: TaskCompleteUpdate,
    current_admin: AdminOut = Depends(get_current_admin),
) -> TaskOut:
    get_owned_task_or_404(task_id, current_admin.id)

    with closing(get_db_connection()) as db:
        db.execute(
            "UPDATE tasks SET completed = ? WHERE id = ? AND admin_id = ?",
            (int(payload.completed), task_id, current_admin.id),
        )
        db.commit()
        row = db.execute(
            """
            SELECT id, title, description, completed, created_at, admin_id
            FROM tasks
            WHERE id = ? AND admin_id = ?
            """,
            (task_id, current_admin.id),
        ).fetchone()

    return row_to_task(row)


@router.delete("/{task_id}", status_code=status.HTTP_200_OK)
def delete_task(task_id: int, current_admin: AdminOut = Depends(get_current_admin)) -> dict:
    get_owned_task_or_404(task_id, current_admin.id)

    with closing(get_db_connection()) as db:
        db.execute(
            "DELETE FROM tasks WHERE id = ? AND admin_id = ?",
            (task_id, current_admin.id),
        )
        db.commit()

    return {"message": "Task deleted successfully"}
