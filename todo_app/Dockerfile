FROM python:3.13-slim

WORKDIR /app

COPY . /app/todo_app

ENV DATABASE_DIR=/app/data

RUN pip install --no-cache-dir -r /app/todo_app/requirements.txt

VOLUME ["/app/data"]

EXPOSE 80

CMD ["uvicorn", "todo_app.main:app", "--host", "0.0.0.0", "--port", "80"]