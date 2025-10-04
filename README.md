# TaskFlow
Simple RESTful Task API built with FastAPI and SQLite (demo).

## Features
- Create users and tasks
- List tasks per user
- Toggle task completion (PATCH)

## Run locally
```bash
python -m venv venv
source venv/bin/activate     # on Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app:app --reload --port 8000
```

## Notes
- Demo uses SQLite; swap to MySQL/Postgres in production by replacing sqlite3 calls.
- Add authentication and role-based access for production.
