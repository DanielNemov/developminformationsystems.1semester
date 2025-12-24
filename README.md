# FastAPI Microservices

Два микросервиса на FastAPI: ToDo-сервис и сервис сокращения URL.

## Структура проекта

```
├── todo_app/
│   ├── main.py
│   ├── requirements.txt
│   └── Dockerfile
├── shorturl_app/
│   ├── main.py
│   ├── requirements.txt
│   └── Dockerfile
└── README.md
```

## Локальный запуск

### ToDo-сервис

```bash
cd todo_app
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

Сваггер: http://localhost:8000/docs

### Short URL сервис

```bash
cd shorturl_app
pip install -r requirements.txt
uvicorn main:app --reload --port 8001
```

Сваггер: http://localhost:8001/docs

## Docker

### Сборка образов

```bash
docker build -t <your_dockerhub_username>/todo-service:latest todo_app/
docker build -t <your_dockerhub_username>/shorturl-service:latest shorturl_app/
```

### Создание томов

```bash
docker volume create todo_data
docker volume create shorturl_data
```

### Запуск контейнеров

```bash
docker run -d -p 8000:80 -v todo_data:/app/data <your_dockerhub_username>/todo-service:latest
docker run -d -p 8001:80 -v shorturl_data:/app/data <your_dockerhub_username>/shorturl-service:latest
```




## Docker Hub

- https://hub.docker.com/r/danielnemov/todo-service
- https://hub.docker.com/r/danielnemov/shorturl-service

### Загрузка и запуск образов с Docker Hub

```bash
docker volume create todo_data
docker volume create shorturl_data

docker run -d -p 8000:80 -v todo_data:/app/data danielnemov/todo-service:latest
docker run -d -p 8001:80 -v shorturl_data:/app/data danielnemov/shorturl-service:latest
```

После запуска сервисы доступны:
- ToDo: http://localhost:8000/docs
- Short URL: http://localhost:8001/docs
