import os
import random
import sqlite3
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from .database import DEFAULT_DB_PATH, get_connection, initialize_database, row_to_dict

DB_PATH = Path(os.getenv("DATABASE_PATH", str(DEFAULT_DB_PATH)))


@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize_database(DB_PATH)
    yield


app = FastAPI(
    title="Flashcards API",
    description="REST API for managing Japanese-to-English flashcards and practising vocabulary.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


class CardInput(BaseModel):
    front: str = Field(min_length=1, max_length=100, description="Japanese word")
    back: str = Field(min_length=1, max_length=200, description="English translation")


class AnswerInput(BaseModel):
    card_id: int = Field(gt=0)
    answer: str = Field(min_length=1, max_length=200)


def clean(value: str) -> str:
    return value.strip()


def get_card_or_404(connection: sqlite3.Connection, card_id: int):
    row = connection.execute("SELECT * FROM cards WHERE id = ?", (card_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Card not found")
    return row


@app.get("/api/health", tags=["System"])
def health():
    return {"status": "ok"}


@app.get("/api/cards", tags=["Cards"])
def list_cards(search: str | None = Query(default=None, max_length=100)):
    with get_connection(DB_PATH) as connection:
        if search and search.strip():
            term = f"%{search.strip()}%"
            rows = connection.execute(
                "SELECT * FROM cards WHERE front LIKE ? OR back LIKE ? ORDER BY id",
                (term, term),
            ).fetchall()
        else:
            rows = connection.execute("SELECT * FROM cards ORDER BY id").fetchall()
        return [row_to_dict(row) for row in rows]


@app.post("/api/cards", status_code=201, tags=["Cards"])
def create_card(card: CardInput):
    front, back = clean(card.front), clean(card.back)
    if not front or not back:
        raise HTTPException(status_code=422, detail="Front and back cannot be blank")
    with get_connection(DB_PATH) as connection:
        cursor = connection.execute(
            "INSERT INTO cards (front, back) VALUES (?, ?)", (front, back)
        )
        row = get_card_or_404(connection, cursor.lastrowid)
        return row_to_dict(row)


@app.get("/api/cards/{card_id}", tags=["Cards"])
def get_card(card_id: int):
    with get_connection(DB_PATH) as connection:
        return row_to_dict(get_card_or_404(connection, card_id))


@app.put("/api/cards/{card_id}", tags=["Cards"])
def update_card(card_id: int, card: CardInput):
    front, back = clean(card.front), clean(card.back)
    if not front or not back:
        raise HTTPException(status_code=422, detail="Front and back cannot be blank")
    with get_connection(DB_PATH) as connection:
        get_card_or_404(connection, card_id)
        connection.execute(
            "UPDATE cards SET front = ?, back = ? WHERE id = ?",
            (front, back, card_id),
        )
        return row_to_dict(get_card_or_404(connection, card_id))


@app.delete("/api/cards/{card_id}", status_code=204, tags=["Cards"])
def delete_card(card_id: int):
    with get_connection(DB_PATH) as connection:
        get_card_or_404(connection, card_id)
        connection.execute("DELETE FROM cards WHERE id = ?", (card_id,))
    return None


@app.get("/api/study/next", tags=["Study"])
def next_card():
    with get_connection(DB_PATH) as connection:
        rows = connection.execute("SELECT id, front FROM cards ORDER BY id").fetchall()
    if not rows:
        raise HTTPException(status_code=404, detail="No cards available")
    row = random.choice(rows)
    return {"id": row["id"], "front": row["front"]}


@app.post("/api/study/check", tags=["Study"])
def check_answer(payload: AnswerInput):
    with get_connection(DB_PATH) as connection:
        row = get_card_or_404(connection, payload.card_id)
    correct = payload.answer.strip().casefold() == row["back"].strip().casefold()
    return {
        "correct": correct,
        "expected": row["back"],
        "message": "Correct!" if correct else "Try again",
    }
