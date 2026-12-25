# RAG Search API

FastAPI /search endpoint that returns top-K relevant text chunks using LlamaIndex and pgvector.

## Run
1. pip install -r requirements.txt
2. Copy .env.example to .env and set API_KEY
3. docker compose up -d
4. python -m uvicorn app.main:app --reload
5. Open http://127.0.0.1:8000/docs
