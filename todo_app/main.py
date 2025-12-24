from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional
import sqlite3
import os

app = FastAPI(title="ToDo Service")

DATABASE_PATH = os.environ.get("DATABASE_PATH", "/app/data/todo.db")

class TaskCreate(BaseModel):
    title: str
    description: Optional[str] = None
    completed: bool = False

class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    completed: Optional[bool] = None

class Task(BaseModel):
    id: int
    title: str
    description: Optional[str]
    completed: bool

def get_db():
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    os.makedirs(os.path.dirname(DATABASE_PATH), exist_ok=True)
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            completed BOOLEAN DEFAULT FALSE
        )
    """)
    conn.commit()
    conn.close()

@app.on_event("startup")
def startup():
    init_db()

@app.post("/items", response_model=Task, status_code=201)
def create_task(task: TaskCreate):
    conn = get_db()
    cursor = conn.execute(
        "INSERT INTO tasks (title, description, completed) VALUES (?, ?, ?)",
        (task.title, task.description, task.completed)
    )
    task_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return Task(id=task_id, title=task.title, description=task.description, completed=task.completed)

@app.get("/items", response_model=list[Task])
def get_all_tasks():
    conn = get_db()
    rows = conn.execute("SELECT * FROM tasks").fetchall()
    conn.close()
    return [Task(id=row["id"], title=row["title"], description=row["description"], completed=bool(row["completed"])) for row in rows]

@app.get("/items/{item_id}", response_model=Task)
def get_task(item_id: int):
    conn = get_db()
    row = conn.execute("SELECT * FROM tasks WHERE id = ?", (item_id,)).fetchone()
    conn.close()
    if not row:
        raise HTTPException(status_code=404, detail="Task not found")
    return Task(id=row["id"], title=row["title"], description=row["description"], completed=bool(row["completed"]))

@app.put("/items/{item_id}", response_model=Task)
def update_task(item_id: int, task: TaskUpdate):
    conn = get_db()
    existing = conn.execute("SELECT * FROM tasks WHERE id = ?", (item_id,)).fetchone()
    if not existing:
        conn.close()
        raise HTTPException(status_code=404, detail="Task not found")
    
    title = task.title if task.title is not None else existing["title"]
    description = task.description if task.description is not None else existing["description"]
    completed = task.completed if task.completed is not None else existing["completed"]
    
    conn.execute(
        "UPDATE tasks SET title = ?, description = ?, completed = ? WHERE id = ?",
        (title, description, completed, item_id)
    )
    conn.commit()
    conn.close()
    return Task(id=item_id, title=title, description=description, completed=bool(completed))

@app.delete("/items/{item_id}", status_code=204)
def delete_task(item_id: int):
    conn = get_db()
    result = conn.execute("DELETE FROM tasks WHERE id = ?", (item_id,))
    conn.commit()
    if result.rowcount == 0:
        conn.close()
        raise HTTPException(status_code=404, detail="Task not found")
    conn.close()
    return None

