from contextlib import asynccontextmanager

import psycopg
from fastapi import FastAPI
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from config import settings


class UTF8JSONResponse(JSONResponse):
    media_type = "application/json; charset=utf-8"


def connect():
    return psycopg.connect(settings.database_url)


@asynccontextmanager
async def lifespan(app: FastAPI):
    with connect() as conn:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS messages ("
            "id SERIAL PRIMARY KEY, author TEXT, text TEXT)"
        )
        conn.execute(
            "ALTER TABLE messages ADD COLUMN IF NOT EXISTS topic TEXT"
        )
    yield


app = FastAPI(
    lifespan=lifespan,
    default_response_class=UTF8JSONResponse,
)


class Message(BaseModel):
    author: str
    text: str
    topic: str | None = None


@app.get("/")
def index():
    return {"message": settings.greeting}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/messages")
def list_messages():
    with connect() as conn:
        rows = conn.execute(
            "SELECT author, text, topic FROM messages ORDER BY id DESC"
        ).fetchall()
    return [
        {"author": author, "text": text, "topic": topic}
        for author, text, topic in rows
    ]


@app.post("/messages")
def add_message(message: Message):
    with connect() as conn:
        conn.execute(
            "INSERT INTO messages (author, text, topic) VALUES (%s, %s, %s)",
            (message.author, message.text, message.topic),
        )
    return {"ok": True}