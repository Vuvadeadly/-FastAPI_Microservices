# FastAPI Microservices

Проект представляет собой два независимых микросервиса, разработанных на FastAPI:

- **ToDo Service** — REST API для управления списком задач с хранением данных в SQLite.
- **Short URL Service** — REST API для сокращения длинных URL, перенаправления по коротким ссылкам и получения информации о них.

Оба микросервиса упакованы в Docker-контейнеры. Для сохранения данных используются именованные Docker Volumes.

## 1. Используемые технологии

- Python 3.13
- FastAPI
- Uvicorn
- SQLite
- Docker
- Docker Volumes
- Pydantic

## 2. Структура проекта

FastAPI_Project/
│
├── todo_app/
│   ├── data/
│   ├── __init__.py
│   ├── main.py
│   ├── database.py
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .dockerignore
│
├── shorturl_app/
│   ├── data/
│   ├── __init__.py
│   ├── main.py
│   ├── database.py
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .dockerignore
│
└── .gitignore


## 3. ToDo Service

Сервис предназначен для создания, просмотра, изменения и удаления задач.

### API endpoints

| Метод | Endpoint | Назначение |
|---|---|---|
| POST | `/items` | Создание задачи |
| GET | `/items` | Получение списка задач |
| GET | `/items/{item_id}` | Получение задачи по ID |
| PUT | `/items/{item_id}` | Обновление задачи |
| DELETE | `/items/{item_id}` | Удаление задачи |

### Пример создания задачи

Запрос:

```json
{
  "title": "Изучить FastAPI",
  "description": "Выполнение итогового задания",
  "completed": false
}
```

Ответ содержит идентификатор созданной задачи, её название, описание и статус выполнения.

Документация Swagger:

`http://localhost:8000/docs`

## 4. Short URL Service

Сервис предназначен для создания коротких ссылок, перенаправления на исходные URL и получения информации о сохранённых ссылках.

### API endpoints

| Метод | Endpoint | Назначение |
|---|---|---|
| POST | `/shorten` | Создание короткой ссылки |
| GET | `/{short_id}` | Перенаправление на исходный URL |
| GET | `/stats/{short_id}` | Получение информации о ссылке |

### Пример создания короткой ссылки

Запрос:

```json
{
  "url": "https://example.com/some/long/path"
}
```

Ответ:

```json
{
  "short_id": "hGh8jf",
  "short_url": "http://localhost:8001/hGh8jf",
  "full_url": "https://example.com/some/long/path"
}
```

При обращении к короткой ссылке сервис выполняет перенаправление на исходный URL.

Документация Swagger:

`http://localhost:8001/docs`

## 5. Локальный запуск

### Требования

Для локального запуска необходимы:
- Python 3.13 или совместимая версия.
- Установленные зависимости проекта.

### Создание виртуального окружения

В корневой папке проекта выполните:

```powershell
python -m venv .venv
```

Активация окружения:

```powershell
.venv\Scripts\Activate.ps1
```

### Установка зависимостей

Для ToDo Service:

```powershell
pip install -r todo_app/requirements.txt
```

Для Short URL Service:

```powershell
pip install -r shorturl_app/requirements.txt
```

### Запуск ToDo Service

```powershell
python -m uvicorn todo_app.main:app --reload --port 8000
```

Адрес API:

`http://127.0.0.1:8000`

Swagger:

`http://127.0.0.1:8000/docs`

### Запуск Short URL Service

В отдельном терминале:

```powershell
python -m uvicorn shorturl_app.main:app --reload --port 8001
```

Адрес API:

`http://127.0.0.1:8001`

Swagger:

`http://127.0.0.1:8001/docs`

## 6. Запуск через Docker

Для запуска контейнеров необходим установленный и запущенный Docker Desktop.

### Сборка Docker-образов

Из корневой директории проекта выполните:

Сборка ToDo Service:

```powershell
docker build -t todo-service -f todo_app/Dockerfile todo_app
```

Сборка Short URL Service:

```powershell
docker build -t shorturl-service -f shorturl_app/Dockerfile shorturl_app
```

### Создание Docker Volumes

Создание именованных томов для хранения баз данных:

```powershell
docker volume create todo_data
docker volume create shorturl_data
```

### Запуск ToDo Service

```powershell
docker run -d -p 8000:80 -v todo_data:/app/data --name todo-container todo-service
```

### Запуск Short URL Service

```powershell
docker run -d -p 8001:80 -v shorturl_data:/app/data --name shorturl-container shorturl-service
```

### Проверка запущенных контейнеров

```powershell
docker ps
```

После запуска сервисы доступны по адресам:

- ToDo Service: `http://localhost:8000/docs`
- Short URL Service: `http://localhost:8001/docs`

### Сохранение данных

Для хранения данных используются именованные Docker Volumes:

- `todo_data` — база данных ToDo Service.
- `shorturl_data` — база данных Short URL Service.

Базы данных располагаются в директории `/app/data` внутри контейнеров.

Данные сохраняются при остановке, удалении и повторном создании контейнеров, если подключается тот же именованный том.

## 7. Публикация образов на Docker Hub

После авторизации в Docker Hub выполните следующие команды.

Авторизация:

```powershell
docker login
```

Сборка образов с именем пользователя Docker Hub:

```powershell
docker build -t DOCKERHUB_USERNAME/todo-service:latest -f todo_app/Dockerfile todo_app

docker build -t DOCKERHUB_USERNAME/shorturl-service:latest -f shorturl_app/Dockerfile shorturl_app
```

Публикация образов:

```powershell
docker push DOCKERHUB_USERNAME/todo-service:latest

docker push DOCKERHUB_USERNAME/shorturl-service:latest
```

### Запуск опубликованных образов

ToDo Service:

```powershell
docker run -d -p 8000:80 -v todo_data:/app/data --name todo-container DOCKERHUB_USERNAME/todo-service:latest
```

Short URL Service:

```powershell
docker run -d -p 8001:80 -v shorturl_data:/app/data --name shorturl-container DOCKERHUB_USERNAME/shorturl-service:latest
```

В командах `DOCKERHUB_USERNAME` необходимо указать имя пользователя Docker Hub.

## 8. Тестирование

Работоспособность микросервисов проверялась с помощью интерактивной документации Swagger (`/docs`).

В ходе тестирования выполнены следующие проверки:

**ToDo Service:**
- Создание задачи.
- Получение списка задач.
- Получение задачи по ID.
- Обновление задачи.
- Удаление задачи.
- Проверка валидации некорректных данных.
- Проверка сохранения данных после пересоздания Docker-контейнера.

**Short URL Service:**
- Создание короткой ссылки.
- Получение информации о ссылке.
- Перенаправление на исходный URL.
- Проверка обработки несуществующего идентификатора.
- Проверка сохранения ссылок после пересоздания Docker-контейнера.

Для обоих сервисов проверена работа SQLite и сохранение данных с помощью именованных Docker Volumes.

## 9. Ссылки на проект

**GitHub Repository:**

https://github.com/Vuvadeadly/-FastAPI_Microservices

**Docker Hub:**

- ToDo Service: https://hub.docker.com/r/DOCKERHUB_USERNAME/todo-service
- Short URL Service: https://hub.docker.com/r/DOCKERHUB_USERNAME/shorturl-service