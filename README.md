# Flashcards API (ЛР6)

Временный запуск в консоли:
```docker run --rm -p 8000:8000 ghcr.io/ArchNep/PSUTI-DevOps-Lab6:latest```
Фоновый запуск:
```docker run -d -p 8000:8000 ghcr.io/ArchNep/PSUTI-DevOps-Lab6:latest```

## Локальный запуск без Docker

Требуется Python 3.12+.

```
python -m venv .venv
.\.venv\Scripts\activate.bat
pip install -r requirements-dev.txt
python -m pytest -v
set DATABASE_PATH=./flashcards.db
uvicorn app.main:app --reload 
```

API: http://localhost:8000  
Swagger UI: http://localhost:8000/docs  
OpenAPI JSON: http://localhost:8000/openapi.json

## API endpoints

| Метод | Путь | Назначение |
|---|---|---|
| GET | `/api/health` | Проверка доступности |
| GET | `/api/cards?search=...` | Список и поиск |
| POST | `/api/cards` | Создать карточку |
| GET | `/api/cards/{id}` | Получить карточку |
| PUT | `/api/cards/{id}` | Изменить карточку |
| DELETE | `/api/cards/{id}` | Удалить карточку |
| GET | `/api/study/next` | Случайный японский prompt |
| POST | `/api/study/check` | Проверить перевод |

Пример создания:

```json
{"front":"山","back":"mountain"}
```
## CI/CD

- Pull Request в `main`: pytest.
- Push в `main`: pytest, публикация Swagger UI в GitHub Pages и Docker-образа в GHCR.
- Workflow: `.github/workflows/ci-cd.yml`.
