from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

import database

BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"

app = FastAPI(title="Notbook AI Belleği")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup():
    database.init_db()


class MemoryCreate(BaseModel):
    title: str
    content: str
    tags: str = ""
    category: str = "genel"


class MemoryUpdate(BaseModel):
    title: str | None = None
    content: str | None = None
    tags: str | None = None
    category: str | None = None


@app.get("/api/memories")
def api_list_memories(category: str | None = None):
    return database.list_memories(category)


@app.get("/api/memories/search")
def api_search_memories(q: str = ""):
    if not q:
        return database.list_memories()
    return database.search_memories(q)


@app.get("/api/memories/{memory_id}")
def api_get_memory(memory_id: int):
    memory = database.get_memory(memory_id)
    if not memory:
        raise HTTPException(status_code=404, detail="Kayıt bulunamadı")
    return memory


@app.post("/api/memories")
def api_add_memory(memory: MemoryCreate):
    return database.add_memory(memory.title, memory.content, memory.tags, memory.category)


@app.put("/api/memories/{memory_id}")
def api_update_memory(memory_id: int, memory: MemoryUpdate):
    updated = database.update_memory(
        memory_id, memory.title, memory.content, memory.tags, memory.category
    )
    if not updated:
        raise HTTPException(status_code=404, detail="Kayıt bulunamadı")
    return updated


@app.delete("/api/memories/{memory_id}")
def api_delete_memory(memory_id: int):
    deleted = database.delete_memory(memory_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Kayıt bulunamadı")
    return {"ok": True}


app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")


@app.get("/")
def serve_index():
    return FileResponse(FRONTEND_DIR / "index.html")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=False)
