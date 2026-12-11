
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field, field_validator

from todo_app.database import init_db, get_connection


class ItemCreate(BaseModel):
    title: str = Field(min_length=1)
    description: str | None = None

    @field_validator("title")
    @classmethod
    def validate_title(cls, value):
        value = value.strip()

        if not value:
            raise ValueError("Title cannot be empty")

        return value


class ItemUpdate(BaseModel):
    title: str = Field(min_length=1)
    description: str | None = None
    completed: bool

    @field_validator("title")
    @classmethod
    def validate_title(cls, value):
        value = value.strip()

        if not value:
            raise ValueError("Title cannot be empty")

        return value


class ItemResponse(BaseModel):
    id: int
    title: str
    description: str | None
    completed: bool


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="ToDo Service",
    description="REST API для управления списком задач",
    version="1.0.0",
    lifespan=lifespan
)


@app.get("/")
def root():
    return {"message": "ToDo Service is running"}


@app.post(
    "/items",
    response_model=ItemResponse,
    status_code=status.HTTP_201_CREATED
)
def create_item(item: ItemCreate):
    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO items (title, description)
            VALUES (?, ?)
            """,
            (item.title, item.description)
        )

        item_id = cursor.lastrowid

        connection.commit()

        new_item = connection.execute(
            "SELECT * FROM items WHERE id = ?",
            (item_id,)
        ).fetchone()

        return dict(new_item)


@app.get("/items", response_model=list[ItemResponse])
def get_items():
    with get_connection() as connection:
        items = connection.execute(
            "SELECT * FROM items ORDER BY id"
        ).fetchall()

        return [dict(item) for item in items]


@app.get("/items/{item_id}", response_model=ItemResponse)
def get_item(item_id: int):
    with get_connection() as connection:
        item = connection.execute(
            "SELECT * FROM items WHERE id = ?",
            (item_id,)
        ).fetchone()

        if item is None:
            raise HTTPException(
                status_code=404,
                detail="Item not found"
            )

        return dict(item)


@app.put("/items/{item_id}", response_model=ItemResponse)
def update_item(item_id: int, item: ItemUpdate):
    with get_connection() as connection:
        existing_item = connection.execute(
            "SELECT * FROM items WHERE id = ?",
            (item_id,)
        ).fetchone()

        if existing_item is None:
            raise HTTPException(
                status_code=404,
                detail="Item not found"
            )

        connection.execute(
            """
            UPDATE items
            SET title = ?, description = ?, completed = ?
            WHERE id = ?
            """,
            (item.title, item.description, item.completed, item_id)
        )

        connection.commit()

        updated_item = connection.execute(
            "SELECT * FROM items WHERE id = ?",
            (item_id,)
        ).fetchone()

        return dict(updated_item)


@app.delete(
    "/items/{item_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_item(item_id: int):
    with get_connection() as connection:
        cursor = connection.execute(
            "DELETE FROM items WHERE id = ?",
            (item_id,)
        )

        connection.commit()

        if cursor.rowcount == 0:
            raise HTTPException(
                status_code=404,
                detail="Item not found"
            )