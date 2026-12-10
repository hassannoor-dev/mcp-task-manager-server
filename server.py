import sqlite3
from pathlib import Path
from typing import Literal
from mcp.server.mcpserver import MCPServer

DB_PATH = Path(__file__).parent / "tasks.db"

mcp = MCPServer("TaskManagerServer")


def init_db() -> None:
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                priority TEXT NOT NULL DEFAULT 'medium',
                status TEXT NOT NULL DEFAULT 'pending',
                notes TEXT DEFAULT ''
            )
            """
        )


init_db()


@mcp.tool()
def add_task(
    title: str,
    priority: Literal["low", "medium", "high"] = "medium",
    notes: str = "",
) -> dict[str, str | int]:
    """Create a new task in the SQLite task database."""
    clean_title = title.strip()
    if not clean_title:
        raise ValueError("Task title cannot be empty.")

    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute(
            "INSERT INTO tasks (title, priority, notes) VALUES (?, ?, ?)",
            (clean_title, priority, notes.strip()),
        )
        task_id = cursor.lastrowid

    return {
        "id": int(task_id or 0),
        "title": clean_title,
        "priority": priority,
        "status": "pending",
    }


@mcp.tool()
def list_tasks(
    status: Literal["all", "pending", "completed"] = "all",
) -> list[dict[str, str | int]]:
    """List tasks from the database filtered by status ('all', 'pending', or 'completed')."""
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        if status == "all":
            rows = conn.execute(
                "SELECT id, title, priority, status, notes FROM tasks ORDER BY id DESC"
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT id, title, priority, status, notes FROM tasks WHERE status = ? ORDER BY id DESC",
                (status,),
            ).fetchall()

    return [dict(row) for row in rows]


@mcp.tool()
def complete_task(task_id: int) -> dict[str, str | int]:
    """Mark a task as completed by its integer ID."""
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute(
            "UPDATE tasks SET status = 'completed' WHERE id = ?",
            (task_id,),
        )
        if cursor.rowcount == 0:
            raise ValueError(f"Task with id {task_id} not found.")

    return {"id": task_id, "status": "completed"}


@mcp.tool()
def delete_task(task_id: int) -> dict[str, str | int]:
    """Delete a task permanently by its integer ID."""
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        if cursor.rowcount == 0:
            raise ValueError(f"Task with id {task_id} not found.")

    return {"deleted_id": task_id, "status": "deleted"}


@mcp.resource("tasks://summary")
def get_tasks_summary() -> str:
    """Return a live summary of pending and completed task counts."""
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            "SELECT status, COUNT(*) AS total FROM tasks GROUP BY status"
        ).fetchall()

    counts = {row["status"]: row["total"] for row in rows}
    pending = counts.get("pending", 0)
    completed = counts.get("completed", 0)
    return f"Task Summary: {pending} pending, {completed} completed."


if __name__ == "__main__":
    mcp.run()