# Контрольная работа №5 — FastAPI: тесты, Docker, WebSocket, зависимости

Задания: **1** (интеграционные тесты API задач), **2** (Docker), **3** (WebSocket-чат), **4** (зависимости и маршрутизация)

## Структура проекта

```
kr5/
├── app/
│   ├── __init__.py
│   ├── main.py          # Точка входа, WebSocket, health
│   ├── schemas.py       # Pydantic-модели
│   ├── storage.py       # In-memory хранилище задач
│   ├── dependencies.py  # Зависимости FastAPI (get_current_user и др.)
│   ├── rooms.py         # WebSocket RoomManager
│   └── routers/
│       ├── __init__.py
│       ├── tasks.py     # /tasks
│       ├── users.py     # /users
│       └── admin.py     # /admin
├── tests/
│   ├── __init__.py
│   ├── test_tasks.py                    # Тесты задания 1
│   ├── test_websocket.py                # Тесты задания 3
│   └── test_dependencies_and_routing.py # Тесты задания 4
├── Dockerfile
├── docker-compose.yml
├── .dockerignore
├── requirements.txt
└── README.md
```

## Локальный запуск

```bash
# 1. Создать виртуальное окружение
python -m venv .venv
source .venv/bin/activate   # Linux/Mac
.venv\Scripts\activate      # Windows

# 2. Установить зависимости
pip install -r requirements.txt

# 3. Запустить приложение
uvicorn app.main:app --reload
```

Приложение: http://localhost:8000  
Swagger UI: http://localhost:8000/docs

## Запуск тестов

```bash
pytest
```

или подробно:

```bash
pytest -v
```

## Docker

```bash
# Сборка и запуск
docker compose up --build

# Проверка
curl http://localhost:8000/health
curl http://localhost:8000/tasks -H "X-User-Id: 10"
```

## Описание API

### Авторизация

Для имитации авторизации используется заголовок `X-User-Id: <int>`.  
Если заголовок отсутствует или не является числом — возвращается `401`.

### Эндпоинты задач

| Метод  | Путь                         | Описание                         |
|--------|------------------------------|----------------------------------|
| POST   | `/tasks`                     | Создать задачу (201)             |
| GET    | `/tasks`                     | Список своих задач               |
| GET    | `/tasks/{id}`                | Одна задача (или 404)            |
| PATCH  | `/tasks/{id}/status`         | Изменить статус                  |
| DELETE | `/tasks/{id}`                | Удалить задачу (204)             |

Параметры фильтрации: `?status=todo&min_priority=3`

### Пользователи

| Метод | Путь              | Описание              |
|-------|-------------------|-----------------------|
| GET   | `/users/me`       | Текущий пользователь  |
| GET   | `/users/{id}`     | Пользователь по ID    |

### Администратор

Требует заголовок `X-User-Role: admin`.

| Метод  | Путь                      | Описание               |
|--------|---------------------------|------------------------|
| GET    | `/admin/stats`            | Статистика задач       |
| DELETE | `/admin/tasks/{id}`       | Удалить любую задачу   |

### WebSocket чат

```
ws://localhost:8000/ws/rooms/{room_id}?username=alice
```

Формат входящего сообщения:
```json
{"type": "message", "text": "Привет!"}
```

Формат рассылки:
```json
{"type": "message", "room_id": "python", "username": "alice", "text": "Привет!"}
```

Ограничение: не более 300 символов. При превышении — `{"type": "error", "detail": "Message is too long"}`.

Список пользователей комнаты:
```bash
curl http://localhost:8000/rooms/python/users
```

### Health-check

```bash
curl http://localhost:8000/health
# {"status": "ok", "env": "local"}
```

## Примеры curl

```bash
# Создать задачу
curl -X POST http://localhost:8000/tasks \
  -H "Content-Type: application/json" \
  -H "X-User-Id: 10" \
  -d '{"title": "Подготовить тесты", "status": "todo", "priority": 4}'

# Список задач с фильтром
curl "http://localhost:8000/tasks?status=todo&min_priority=3" -H "X-User-Id: 10"

# Изменить статус
curl -X PATCH http://localhost:8000/tasks/1/status \
  -H "Content-Type: application/json" \
  -H "X-User-Id: 10" \
  -d '{"status": "done"}'

# Удалить задачу
curl -X DELETE http://localhost:8000/tasks/1 -H "X-User-Id: 10"

# Статистика (admin)
curl http://localhost:8000/admin/stats \
  -H "X-User-Id: 1" -H "X-User-Role: admin"
```
