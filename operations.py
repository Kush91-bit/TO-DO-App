"""
operations.py - All task CRUD operations for the To-Do CLI App.
"""

from datetime import datetime
from db import get_connection
from utils import (
    prompt, success, error, info,
    is_valid_date, format_task_table, divider
)


def _now() -> str:
    """Returns current datetime as a formatted string."""
    return datetime.now().strftime("%Y-%m-%d %H:%M")


# ─────────────────────────────────────────────
# 1. Add Task
# ─────────────────────────────────────────────

def add_task(user_id: int) -> None:
    """Adds a new task for the current user."""
    title = prompt("Task title")
    if not title:
        error("Title cannot be empty.")
        return

    due_date_raw = prompt("Due date (YYYY-MM-DD) [leave blank to skip]")
    due_date = None

    if due_date_raw:
        if is_valid_date(due_date_raw):
            due_date = due_date_raw
        else:
            error("Invalid date format. Task added without a due date.")

    conn = get_connection()
    try:
        conn.execute(
            """
            INSERT INTO tasks (title, status, created_at, due_date, user_id)
            VALUES (?, 'pending', ?, ?, ?)
            """,
            (title, _now(), due_date, user_id)
        )
        conn.commit()
        success(f"Task '{title}' added successfully.")
    except Exception as e:
        error(f"Failed to add task: {e}")
    finally:
        conn.close()


# ─────────────────────────────────────────────
# 2. View All Tasks
# ─────────────────────────────────────────────

def view_tasks(user_id: int) -> None:
    """Displays all tasks for the current user, sorted by due_date then created_at."""
    conn = get_connection()
    try:
        cursor = conn.execute(
            """
            SELECT * FROM tasks
            WHERE user_id = ?
            ORDER BY
                CASE WHEN status = 'done' THEN 1 ELSE 0 END,
                due_date IS NULL,
                due_date ASC,
                created_at ASC
            """,
            (user_id,)
        )
        tasks = cursor.fetchall()
        format_task_table(tasks)
    except Exception as e:
        error(f"Could not retrieve tasks: {e}")
    finally:
        conn.close()


# ─────────────────────────────────────────────
# 3. Mark Task as Done
# ─────────────────────────────────────────────

def mark_task_done(user_id: int) -> None:
    """Marks a specific task as 'done' using its ID."""
    view_tasks(user_id)

    task_id_raw = prompt("Enter Task ID to mark as done")
    if not task_id_raw.isdigit():
        error("Invalid Task ID.")
        return

    task_id = int(task_id_raw)

    conn = get_connection()
    try:
        cursor = conn.execute(
            "SELECT id, status FROM tasks WHERE id = ? AND user_id = ?",
            (task_id, user_id)
        )
        task = cursor.fetchone()

        if not task:
            error(f"Task ID {task_id} not found.")
            return

        if task["status"] == "done":
            info(f"Task {task_id} is already marked as done.")
            return

        conn.execute(
            "UPDATE tasks SET status = 'done' WHERE id = ? AND user_id = ?",
            (task_id, user_id)
        )
        conn.commit()
        success(f"Task {task_id} marked as ✔ done.")
    except Exception as e:
        error(f"Operation failed: {e}")
    finally:
        conn.close()


# ─────────────────────────────────────────────
# 4. Delete Task
# ─────────────────────────────────────────────

def delete_task(user_id: int) -> None:
    """Deletes a specific task by ID."""
    view_tasks(user_id)

    task_id_raw = prompt("Enter Task ID to delete")
    if not task_id_raw.isdigit():
        error("Invalid Task ID.")
        return

    task_id = int(task_id_raw)

    conn = get_connection()
    try:
        cursor = conn.execute(
            "SELECT id, title FROM tasks WHERE id = ? AND user_id = ?",
            (task_id, user_id)
        )
        task = cursor.fetchone()

        if not task:
            error(f"Task ID {task_id} not found.")
            return

        confirm = prompt(f"Delete '{task['title']}'? (yes/no)")
        if confirm.lower() not in ("yes", "y"):
            info("Deletion cancelled.")
            return

        conn.execute(
            "DELETE FROM tasks WHERE id = ? AND user_id = ?",
            (task_id, user_id)
        )
        conn.commit()
        success(f"Task {task_id} deleted.")
    except Exception as e:
        error(f"Deletion failed: {e}")
    finally:
        conn.close()


# ─────────────────────────────────────────────
# 5. Search Tasks
# ─────────────────────────────────────────────

def search_tasks(user_id: int) -> None:
    """Searches tasks by title keyword for the current user."""
    keyword = prompt("Search keyword")
    if not keyword:
        error("Please enter a keyword.")
        return

    conn = get_connection()
    try:
        cursor = conn.execute(
            """
            SELECT * FROM tasks
            WHERE user_id = ? AND title LIKE ?
            ORDER BY created_at DESC
            """,
            (user_id, f"%{keyword}%")
        )
        tasks = cursor.fetchall()
        if tasks:
            info(f"Found {len(tasks)} result(s) for '{keyword}':")
        format_task_table(tasks)
    except Exception as e:
        error(f"Search failed: {e}")
    finally:
        conn.close()


# ─────────────────────────────────────────────
# 6. Reset All Tasks
# ─────────────────────────────────────────────

def reset_all_tasks(user_id: int) -> None:
    """Deletes ALL tasks for the current user after confirmation."""
    confirm = prompt("This will delete ALL your tasks. Type 'RESET' to confirm")
    if confirm != "RESET":
        info("Reset cancelled.")
        return

    conn = get_connection()
    try:
        cursor = conn.execute(
            "DELETE FROM tasks WHERE user_id = ?", (user_id,)
        )
        conn.commit()
        success(f"{cursor.rowcount} task(s) deleted. Your task list is now empty.")
    except Exception as e:
        error(f"Reset failed: {e}")
    finally:
        conn.close()