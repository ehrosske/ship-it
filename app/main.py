import os
from contextlib import asynccontextmanager

import psycopg
from fastapi import FastAPI
from pydantic import BaseModel

from prometheus_fastapi_instrumentator import Instrumentator


def get_conn():
    return psycopg.connect(os.environ["DATABASE_URL"])


@asynccontextmanager
async def lifespan(app: FastAPI):
    with get_conn() as conn:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS notes ("
            "id SERIAL PRIMARY KEY, text TEXT NOT NULL, "
            "created_at TIMESTAMPTZ NOT NULL DEFAULT now())"
        )
    yield


app = FastAPI(title="ship-it", lifespan=lifespan)

Instrumentator().instrument(app).expose(app)


class NoteIn(BaseModel):
    text: str


@app.post("/notes", status_code=201)
def create_note(note: NoteIn):
    with get_conn() as conn:
        row = conn.execute(
            "INSERT INTO notes (text) VALUES (%s) RETURNING id", (note.text,)
        ).fetchone()
    return {"id": row[0], "text": note.text}


@app.get("/notes")
def list_notes():
    with get_conn() as conn:
        rows = conn.execute("SELECT id, text FROM notes ORDER BY id").fetchall()
    return [{"id": r[0], "text": r[1]} for r in rows]


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/")
def root():
    return {"env": os.getenv("APP_ENV", "unknown")}


@app.get("/version")
def version():
    return {"version": os.getenv("APP_VERSION", "dev")}
