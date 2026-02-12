from fastapi import FastAPI
from sqlalchemy import create_engine, text
import os

app = FastAPI()

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg://postgres:Aishu@123@localhost:5432/yc_intelligence"
)

engine = create_engine(DATABASE_URL)


@app.get("/")
def root():
    return {"status": "API running"}


@app.get("/api/leaderboard")
def leaderboard():
    with engine.connect() as conn:
        rows = conn.execute(
            text("""
                SELECT c.id, c.name, s.momentum_score
                FROM companies c
                JOIN company_scores s ON c.id = s.company_id
                ORDER BY s.momentum_score DESC
                LIMIT 10
            """)
        ).fetchall()

    return [dict(row._mapping) for row in rows]


@app.get("/api/search")
def search_companies(q: str):
    with engine.connect() as conn:
        rows = conn.execute(
            text("""
                SELECT id, name
                FROM companies
                WHERE name ILIKE :q
                ORDER BY name
                LIMIT 20
            """),
            {"q": f"%{q}%"}
        ).fetchall()

    return [dict(row._mapping) for row in rows]
