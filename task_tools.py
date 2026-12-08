
import sqlite3
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo


# -----------------------------------------
# DATABASE CONFIGURATION
# -----------------------------------------

# Find the project folder automatically
BASE_DIR = Path(__file__).resolve().parent

# Store the database inside the data folder
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "assistant.db"

# New Zealand timezone
NZ_TIMEZONE = ZoneInfo("Pacific/Auckland")


# -----------------------------------------
# DATABASE CONNECTION
# -----------------------------------------

def get_connection():
    """Connect to the SQLite database."""

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row

    return connection


# -----------------------------------------
# CREATE DATABASE TABLES
# -----------------------------------------

def initialise_database():
    """Create the task and settings tables if they don't exist."""

    with get_connection() as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                description TEXT NOT NULL,
                due_date TEXT,
                status TEXT NOT NULL DEFAULT 'pending',
                created_at TEXT NOT NULL,
                completed_at TEXT
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS settings (
                setting_key TEXT PRIMARY KEY,
                setting_value TEXT NOT NULL
            )
        """)


# -----------------------------------------
# HELPER FUNCTIONS
# -----------------------------------------

def get_current_time():
    """Get the current New Zealand date and time."""

    return datetime.now(NZ_TIMEZONE).isoformat(timespec="seconds")


def validate_due_date(due_date):
    """Check that a due date uses YYYY-MM-DD format."""

    if due_date is None:
        return None

    due_date = due_date.strip()

    try:
        datetime.strptime(due_date, "%Y-%m-%d")
        return due_date

    except ValueError:
        raise ValueError(
            "Invalid due date. Please use YYYY-MM-DD format."
        )


# -----------------------------------------
# 1. CREATE TASK
# -----------------------------------------

def create_task(description: str, due_date: str = None) -> str:
    """Create and save a new task."""

    description = description.strip()

    if not description:
        return "Error: Task description cannot be empty."

    try:
        due_date = validate_due_date(due_date)

    except ValueError as error:
        return str(error)

    created_at = get_current_time()

    with get_connection() as connection:

        cursor = connection.execute("""
            INSERT INTO tasks (
                description,
                due_date,
                status,
                created_at
            )
            VALUES (?, ?, 'pending', ?)
        """, (description, due_date, created_at))

        task_id = cursor.lastrowid

    return (
        f"Task created successfully!\n"
        f"Task ID: {task_id}\n"
        f"Description: {description}\n"
        f"Due date: {due_date or 'Not specified'}\n"
        f"Status: Pending"
    )


# -----------------------------------------
# 2. LIST TASKS
# -----------------------------------------

def list_tasks(status: str = "pending") -> str:
    """List tasks by status: pending, completed or all."""

    status = status.lower().strip()

    if status not in ["pending", "completed", "all"]:
        return "Invalid status. Use pending, completed or all."

    with get_connection() as connection:

        if status == "all":

            tasks = connection.execute("""
                SELECT * FROM tasks
                ORDER BY
                    CASE WHEN status = 'pending' THEN 0 ELSE 1 END,
                    due_date IS NULL,
                    due_date ASC,
                    id ASC
            """).fetchall()

        else:

            tasks = connection.execute("""
                SELECT * FROM tasks
                WHERE status = ?
                ORDER BY due_date IS NULL, due_date ASC, id ASC
            """, (status,)).fetchall()

    if not tasks:
        return f"No {status} tasks found."

    results = [f"Your {status} tasks:\n"]

    for task in tasks:

        results.append(
            f"ID: {task['id']}\n"
            f"Description: {task['description']}\n"
            f"Due date: {task['due_date'] or 'Not specified'}\n"
            f"Status: {task['status'].capitalize()}\n"
            f"Created: {task['created_at']}\n"
            f"Completed: {task['completed_at'] or 'Not completed'}\n"
            f"--------------------------"
        )

    return "\n".join(results)


# -----------------------------------------
# 3. COMPLETE TASK
# -----------------------------------------

def complete_task(task_id: int) -> str:
    """Mark a task as completed."""

    completed_at = get_current_time()

    with get_connection() as connection:

        task = connection.execute("""
            SELECT * FROM tasks
            WHERE id = ?
        """, (task_id,)).fetchone()

        if task is None:
            return f"No task found with ID {task_id}."

        if task["status"] == "completed":
            return f"Task {task_id} is already completed."

        connection.execute("""
            UPDATE tasks
            SET status = 'completed',
                completed_at = ?
            WHERE id = ?
        """, (completed_at, task_id))

    return f"Task {task_id} marked as completed!"


# -----------------------------------------
# 4. DELETE TASK
# -----------------------------------------

def delete_task(task_id: int) -> str:
    """Permanently delete a task using its ID."""

    with get_connection() as connection:

        task = connection.execute("""
            SELECT * FROM tasks
            WHERE id = ?
        """, (task_id,)).fetchone()

        if task is None:
            return f"No task found with ID {task_id}."

        connection.execute("""
            DELETE FROM tasks
            WHERE id = ?
        """, (task_id,))

    return f"Task {task_id} deleted successfully."


# -----------------------------------------
# INITIALISE DATABASE ON IMPORT
# -----------------------------------------

initialise_database()
