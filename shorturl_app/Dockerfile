FROM python:3.13-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY . ./shorturl_app

ENV DATABASE_DIR=/app/data

VOLUME /app/data

EXPOSE 80

CMD ["uvicorn", "shorturl_app.main:app", "--host", "0.0.0.0", "--port", "80"]