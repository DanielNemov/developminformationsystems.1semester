from fastapi import FastAPI, HTTPException
from fastapi.responses import RedirectResponse, JSONResponse
from pydantic import BaseModel
import sqlite3
import os
import string
import random

app = FastAPI(title="Short URL Service")

DATABASE_PATH = os.environ.get("DATABASE_PATH", "/app/data/shorturl.db")

class URLCreate(BaseModel):
    url: str

class URLInfo(BaseModel):
    short_id: str
    full_url: str

def get_db():
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    os.makedirs(os.path.dirname(DATABASE_PATH), exist_ok=True)
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS urls (
            short_id TEXT PRIMARY KEY,
            full_url TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

def generate_short_id(length=6):
    chars = string.ascii_letters + string.digits
    return ''.join(random.choice(chars) for _ in range(length))

@app.on_event("startup")
def startup():
    init_db()

@app.post("/shorten", response_model=URLInfo, status_code=201)
def shorten_url(data: URLCreate):
    conn = get_db()
    short_id = generate_short_id()
    while conn.execute("SELECT 1 FROM urls WHERE short_id = ?", (short_id,)).fetchone():
        short_id = generate_short_id()
    
    conn.execute("INSERT INTO urls (short_id, full_url) VALUES (?, ?)", (short_id, data.url))
    conn.commit()
    conn.close()
    return URLInfo(short_id=short_id, full_url=data.url)

@app.get("/stats/{short_id}")
def get_stats(short_id: str):
    conn = get_db()
    row = conn.execute("SELECT * FROM urls WHERE short_id = ?", (short_id,)).fetchone()
    conn.close()
    if not row:
        raise HTTPException(status_code=404, detail="Short URL not found")
    return JSONResponse(content={"short_id": row["short_id"], "full_url": row["full_url"]})

@app.get("/{short_id}")
def redirect_url(short_id: str):
    conn = get_db()
    row = conn.execute("SELECT full_url FROM urls WHERE short_id = ?", (short_id,)).fetchone()
    conn.close()
    if not row:
        raise HTTPException(status_code=404, detail="Short URL not found")
    return RedirectResponse(url=row["full_url"], status_code=307)

