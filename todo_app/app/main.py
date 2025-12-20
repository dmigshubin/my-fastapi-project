from fastapi import FastAPI, HTTPException

from .db import init_db, get_db
from .schemas import TodoCreate, TodoUpdate, TodoResponse

app = FastAPI(title="TODO Service", version="0.1.0")

@app.on_event("startup")
def startup_event():
    init_db()

@app.post("/items", response_model=TodoResponse)
def create_item(payload: TodoCreate):
    with get_db() as conn:
        cursor = conn.execute("INSERT INTO items (title, description, completed) VALUES (?, ?, ?)",
                            (payload.title, payload.description, payload.completed))
        conn.commit()
        item_id = cursor.lastrowid
        row = conn.execute("SELECT * FROM items WHERE id = ?", (item_id,)).fetchone()
        return row_to_item(row)

@app.get("/items", response_model=list[TodoResponse])
def list_items():
    with get_db() as conn:
        rows = conn.execute("SELECT * FROM items").fetchall()
        return [row_to_item(row) for row in rows]

@app.get("/items/{item_id}", response_model=TodoResponse)
def get_item(item_id: int):
    with get_db() as conn:
        row = conn.execute("SELECT * FROM items WHERE id = ?", (item_id,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Item not found")
        return row_to_item(row)

@app.put("/items/{item_id}", response_model=TodoResponse)
def update_item(item_id: int, item: TodoUpdate):
    with get_db() as conn:
        row = conn.execute("SELECT * FROM items WHERE id = ?", (item_id,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Item not found")

        current = dict(row)
        new_title = item.title if item.title is not None else  current["title"]
        new_description = item.description if item.description is not None else  current["description"]
        new_completed = item.completed if item.completed is not None else  current["completed"]

        conn.execute("UPDATE items SET title = ?, description = ?, completed = ? WHERE id = ?",
                     (new_title, new_description, new_completed, item_id))
        conn.commit()

        row2 = conn.execute("SELECT * FROM items WHERE id = ?", (item_id,)).fetchone()
        return row_to_item(row2)

@app.delete("/items/{item_id}", status_code=204)
def delete_item(item_id: int):
    with get_db() as conn:
        row = conn.execute("SELECT * FROM items WHERE id = ?", (item_id,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Item not found")

        conn.execute("DELETE FROM items WHERE id = ?", (item_id,))
        conn.commit()
        return

def row_to_item(row) -> TodoResponse:
    return TodoResponse(**row)