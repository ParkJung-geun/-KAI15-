import sqlite3
from contextlib import closing, contextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel, Field

app = FastAPI(title="포켓몬 도감")
DB_PATH = Path(__file__).with_name("pokedex.db")


@contextmanager
def database():
    with closing(sqlite3.connect(DB_PATH)) as db, db:
        db.row_factory = sqlite3.Row
        yield db


def initialize_database():
    with database() as db:
        db.execute("BEGIN IMMEDIATE")
        if db.execute("PRAGMA user_version").fetchone()[0] == 0:
            db.execute("CREATE TABLE pokemon (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL)")
            db.executemany(
                "INSERT INTO pokemon (name) VALUES (?)",
                [("피카츄",), ("꼬부기",), ("라이추",), ("파이리",)],
            )
            db.execute("PRAGMA user_version = 1")


initialize_database()


class Pokemon(BaseModel):
    name: str = Field(min_length=1, max_length=30)


@app.get("/pokemon")
def list_pokemon(name: str | None = None):
    with database() as db:
        rows = db.execute("SELECT id, name FROM pokemon WHERE ? IS NULL OR name = ? ORDER BY id", (name, name))
        return [dict(row) for row in rows]


@app.post("/pokemon", status_code=201)
def register_pokemon(pokemon: Pokemon):
    with database() as db:
        cursor = db.execute("INSERT INTO pokemon (name) VALUES (?)", (pokemon.name,))
        return {"id": cursor.lastrowid, "name": pokemon.name}


@app.put("/pokemon/{pokemon_id}")
def replace_pokemon(pokemon_id: int, pokemon: Pokemon):
    with database() as db:
        cursor = db.execute("UPDATE pokemon SET name = ? WHERE id = ?", (pokemon.name, pokemon_id))
        if not cursor.rowcount:
            raise HTTPException(status_code=404, detail="도감에 없는 포켓몬입니다.")
        return {"id": pokemon_id, "name": pokemon.name}


@app.delete("/pokemon/{pokemon_id}", status_code=204)
def delete_pokemon(pokemon_id: int):
    with database() as db:
        cursor = db.execute("DELETE FROM pokemon WHERE id = ?", (pokemon_id,))
        if not cursor.rowcount:
            raise HTTPException(status_code=404, detail="도감에 없는 포켓몬입니다.")
    return Response(status_code=204)
