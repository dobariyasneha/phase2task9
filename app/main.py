import secrets
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import Depends, FastAPI, Header, HTTPException, UploadFile
from pydantic import BaseModel, Field

from app import rag
from app.config import API_KEY, DATA_DIR

ALLOWED = {".txt", ".pdf"}  # manya file type
MAX_SIZE = 5 * 1024 * 1024  # 5 MB
done = set()  # load thai gayeli files


@asynccontextmanager
async def lifespan(app: FastAPI):
    if not API_KEY:
        raise RuntimeError("Set API_KEY in the .env file")
    yield


app = FastAPI(title="RAG Search API", lifespan=lifespan)


def check_key(x_api_key: str = Header()):
    if not secrets.compare_digest(x_api_key.encode(), API_KEY.encode()):
        raise HTTPException(401, "Wrong API key")


def load(path: Path) -> int:  # ingestion + embedding
    parts = rag.ingest_file(path)
    done.add(path.name)
    return parts


class SearchRequest(BaseModel):
    query: str = Field(min_length=1, max_length=500)
    top_k: int = Field(default=3, ge=1, le=20)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/upload", dependencies=[Depends(check_key)])
def upload(file: UploadFile):
    name = Path(file.filename or "").name
    if Path(name).suffix.lower() not in ALLOWED:
        raise HTTPException(400, "Only .txt and .pdf files")
    content = file.file.read(MAX_SIZE + 1)
    if len(content) > MAX_SIZE:
        raise HTTPException(413, "File is larger than 5 MB")
    path = DATA_DIR / name
    if path.exists():
        raise HTTPException(409, "File already exists")
    path.write_bytes(content)
    try:
        parts = load(path)
    except Exception:
        path.unlink()
        raise HTTPException(500, "Could not process the file")
    return {"file": name, "parts": parts}


@app.post("/search", dependencies=[Depends(check_key)])
def search(request: SearchRequest):
    for path in DATA_DIR.iterdir():  # navi files load karo
        if path.suffix.lower() in ALLOWED and path.name not in done:
            load(path)
    return {
        "query": request.query,
        "results": rag.search(request.query, request.top_k),
    }  # retrieval
