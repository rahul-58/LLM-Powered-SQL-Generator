# LLM Powered SQL Query Generator

A full-stack project that lets users ask database questions in plain English and converts them into SQL using a local Ollama model.

## Stack
- **Backend:** FastAPI, SQLAlchemy, httpx, sqlglot
- **Frontend:** React + Vite
- **LLM runtime:** local Ollama model
- **Database:** SQLite demo database

## Features
- Schema-aware prompt generation
- Local Ollama integration using the official local API pattern
- Read-only SQL guard that only allows `SELECT` queries
- Demo SQLite database with customers, products, orders, and order items
- Frontend to generate SQL, inspect schema, and run the query

## Project structure
```text
llm-sql-generator/
  backend/
    app/
      routers/
      services/
      config.py
      database.py
      main.py
      schemas.py
    requirements.txt
    .env.example
  frontend/
    src/
  README.md
```

## Prerequisites
1. Install Ollama.
2. Pull a local model, for example:
   ```bash
   ollama pull llama3.1:8b
   ```
3. Make sure Ollama is running locally on `http://localhost:11434`.

The Ollama docs show the local generate endpoint at `POST /api/generate`, which accepts fields like `model`, `prompt`, `system`, `format`, and `stream`. FastAPI’s official docs also recommend the standard `FastAPI()` app pattern used here. citeturn696183search0turn696183search1

## Run the backend
```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

Backend will start at `http://127.0.0.1:8000`.

## Run the frontend
```bash
cd frontend
npm install
npm run dev
```

Frontend will start at `http://127.0.0.1:5173`.

## API endpoints
- `GET /health`
- `GET /api/schema`
- `POST /api/generate-sql`
- `POST /api/execute`

## Example prompt
- "Show all customers from San Jose"
- "How many orders has each customer placed?"
- "What are the top 3 orders by total amount?"

## Next improvements
- Add support for user-uploaded CSV files or a real Postgres/MySQL database
- Add query history and saved prompts
- Add authentication and per-user database connections
- Add SQL explanation highlighting and chart output
- Add streaming token output from Ollama
