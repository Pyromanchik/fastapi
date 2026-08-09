# Advertisement Service

Сервис объявлений купли/продажи на FastAPI.

## Функциональность

- Создание, обновление, удаление объявлений
- Поиск по заголовку, автору и описанию
- API документация (Swagger) — http://localhost:8000/docs

## API

| Method | Path | Описание |
|--------|------|----------|
| POST | `/api/v1/advertisement` | Создание объявления |
| GET | `/api/v1/advertisement/{id}` | Получение по ID |
| GET | `/api/v1/advertisement?title=&author=&description=` | Поиск |
| PATCH | `/api/v1/advertisement/{id}` | Обновление |
| DELETE | `/api/v1/advertisement/{id}` | Удаление |

## Запуск

### Docker

```bash
docker-compose up --build
```

### Локально

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## Стек

- FastAPI
- SQLAlchemy 2.0
- SQLite
- Pydantic v2
- Uvicorn
- Docker

## Поля объявления

| Поле | Тип | Обязательное |
|------|-----|-------------|
| id | int | auto |
| title | str (до 200) | да |
| description | str (до 5000) | нет |
| price | float (>0) | да |
| author | str (до 100) | да |
| created_at | datetime | auto |
