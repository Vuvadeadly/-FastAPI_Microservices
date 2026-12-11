import secrets
import string

from fastapi import FastAPI, HTTPException
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, HttpUrl

from .database import get_connection, init_db


app = FastAPI(
    title="Short URL Service",
    description="Микросервис для сокращения URL",
    version="1.0.0"
)


@app.on_event("startup")
def startup():
    init_db()


class URLCreate(BaseModel):
    url: HttpUrl

def generate_short_id(length=6):
    alphabet = string.ascii_letters + string.digits

    return ''.join(
        secrets.choice(alphabet)
        for _ in range(length)
    )

@app.post("/shorten")
def shorten_url(data: URLCreate):
    connection = get_connection()

    while True:
        short_id = generate_short_id()

        existing = connection.execute(
            "SELECT id FROM urls WHERE short_id = ?",
            (short_id,)
        ).fetchone()

        if existing is None:
            break

    connection.execute(
        "INSERT INTO urls (short_id, full_url) VALUES (?, ?)",
        (short_id, str(data.url))
    )

    connection.commit()
    connection.close()

    return {
        "short_id": short_id,
        "short_url": f"http://localhost:8001/{short_id}",
        "full_url": str(data.url)
    }

@app.get("/stats/{short_id}")
def get_url_stats(short_id: str):
    connection = get_connection()

    result = connection.execute(
        "SELECT short_id, full_url FROM urls WHERE short_id = ?",
        (short_id,)
    ).fetchone()

    connection.close()

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Short URL not found"
        )

    return {
        "short_id": result["short_id"],
        "full_url": result["full_url"]
    }

@app.get("/{short_id}")
def redirect_url(short_id: str):
    connection = get_connection()

    result = connection.execute(
        "SELECT full_url FROM urls WHERE short_id = ?",
        (short_id,)
    ).fetchone()

    connection.close()

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Short URL not found"
        )

    return RedirectResponse(
        url=result["full_url"],
        status_code=307
    )