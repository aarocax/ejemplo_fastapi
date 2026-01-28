from fastapi import FastAPI
from pydantic import BaseModel
import sqlite3
import os

app = FastAPI()

DATABASE_URL = os.getenv("DATABASE_URL", "./test.db") 
if DATABASE_URL.startswith("sqlite:///"):
    DATABASE_URL = DATABASE_URL.replace("sqlite:///", "")

class Item(BaseModel):
    id: int
    name: str
    description: str

def get_db():
    conn = sqlite3.connect(DATABASE_URL)
    cursor = conn.cursor()
    cursor.execute("CREATE TABLE IF NOT EXISTS items (id INTEGER PRIMARY KEY, name TEXT NOT NULL, description TEXT)")
    conn.commit()
    return conn

@app.get("/")
async def root():
    return {"message": "Hello World with Database"}

@app.get("/items")
async def get_items():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM items")
    items = cursor.fetchall()
    conn.close()
    return {"items": items}

@app.post("/items")
async def create_item(item: Item):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO items (name, description) VALUES (?, ?)", (item.name, item.description))
    conn.commit()
    conn.close()
    return {"item": item}

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)