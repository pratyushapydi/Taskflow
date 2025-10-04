from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel
import sqlite3
from typing import List
import uuid

DB = "taskflow.db"

def init_db():
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    cur.execute('''CREATE TABLE IF NOT EXISTS users (id TEXT PRIMARY KEY, name TEXT)''')
    cur.execute('''CREATE TABLE IF NOT EXISTS tasks (id TEXT PRIMARY KEY, user_id TEXT, title TEXT, completed INTEGER)''')
    conn.commit()
    conn.close()

init_db()

app = FastAPI(title="TaskFlow - Simple Task API")

class TaskIn(BaseModel):
    user_id: str
    title: str

class TaskOut(TaskIn):
    id: str
    completed: bool

@app.post("/users", status_code=201)
def create_user(name: str):
    uid = str(uuid.uuid4())
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    cur.execute("INSERT INTO users (id, name) VALUES (?, ?)", (uid, name))
    conn.commit()
    conn.close()
    return {"id": uid, "name": name}

@app.post("/tasks", response_model=TaskOut, status_code=201)
def create_task(t: TaskIn):
    tid = str(uuid.uuid4())
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    cur.execute("INSERT INTO tasks (id, user_id, title, completed) VALUES (?, ?, ?, ?)",
                (tid, t.user_id, t.title, 0))
    conn.commit()
    conn.close()
    return {"id": tid, "user_id": t.user_id, "title": t.title, "completed": False}

@app.get("/tasks/{user_id}", response_model=List[TaskOut])
def list_tasks(user_id: str):
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    cur.execute("SELECT id, user_id, title, completed FROM tasks WHERE user_id=?", (user_id,))
    rows = cur.fetchall()
    conn.close()
    return [{"id": r[0], "user_id": r[1], "title": r[2], "completed": bool(r[3])} for r in rows]

@app.patch("/tasks/{task_id}")
def toggle_task(task_id: str):
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    cur.execute("SELECT completed FROM tasks WHERE id=?", (task_id,))
    row = cur.fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Task not found")
    newv = 0 if row[0] else 1
    cur.execute("UPDATE tasks SET completed=? WHERE id=?", (newv, task_id))
    conn.commit()
    conn.close()
    return {"id": task_id, "completed": bool(newv)}
