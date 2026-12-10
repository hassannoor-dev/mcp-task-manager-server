# MCP Task Manager Server

A lightweight Model Context Protocol (MCP) server built with Python and SQLite that exposes task management tools and live status resources over JSON-RPC 2.0. It lets AI clients (such as Claude Desktop, Cursor, or VS Code Copilot) create, filter, complete, and delete tasks persisted in a local SQLite database.

## Features

- **Persistent Storage:** Automatically initializes a local SQLite database (`tasks.db`) anchored to the server directory so background MCP clients never lose state across working directories.
- **Schema-Enforced Tools:** Uses Python type hints (`Literal["low", "medium", "high"]`) and docstrings so `MCPServer` auto-generates strict JSON schemas for LLM tool calling.
- **Parameterized Queries:** Guards every database read/write with `?` placeholders and checks `cursor.rowcount` to raise clean errors when an ID does not exist.
- **Live Resource Feed:** Exposes a `tasks://summary` resource URI returning real-time counts of pending and completed tasks.

## Tech Stack

- **Language:** Python 3.10+
- **Protocol SDK:** Official MCP Python SDK (`mcp[cli]`)
- **Database:** SQLite (`sqlite3`)

## Exposed MCP Tools & Resources

| Type | Identifier | Description |
| :--- | :--- | :--- |
| **Tool** | `add_task(title, priority, notes)` | Creates a new task (`low`, `medium`, or `high` priority) and returns its generated ID |
| **Tool** | `list_tasks(status)` | Lists tasks filtered by `all`, `pending`, or `completed` ordered from newest to oldest |
| **Tool** | `complete_task(task_id)` | Marks a task as `completed` by integer ID |
| **Tool** | `delete_task(task_id)` | Permanently deletes a task by integer ID |
| **Resource** | `tasks://summary` | Returns a live summary count of pending and completed tasks |

## Setup & Local Testing

1. Clone the repository and enter the project folder:
   ```bash
   git clone [https://github.com/hassannoor-dev/mcp-task-manager-server.git](https://github.com/hassannoor-dev/mcp-task-manager-server.git)
   cd mcp-task-manager-server
   ```

2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Test the server interactively with the MCP Inspector:
   ```bash
   npx @modelcontextprotocol/inspector venv\Scripts\python.exe server.py
   ```