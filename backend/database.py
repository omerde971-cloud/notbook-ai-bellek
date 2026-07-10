import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "memory.db"
TEXT_DIR = Path(__file__).resolve().parent.parent / "kayitlar"


def _safe_slug(title):
    slug = "".join(c if c.isalnum() or c in (" ", "-", "_") else "" for c in title).strip()
    slug = slug.replace(" ", "_")[:50]
    return slug or "kayit"


def _text_filename(memory_id, title):
    return f"{memory_id:04d}_{_safe_slug(title)}.txt"


def _remove_text_file(memory_id):
    for f in TEXT_DIR.glob(f"{memory_id:04d}_*.txt"):
        f.unlink()


def _write_text_file(memory):
    _remove_text_file(memory["id"])
    path = TEXT_DIR / _text_filename(memory["id"], memory["title"])
    text = (
        f"Başlık: {memory['title']}\n"
        f"Kategori: {memory['category']}\n"
        f"Etiketler: {memory['tags']}\n"
        f"Oluşturulma: {memory['created_at']}\n"
        f"Güncellenme: {memory['updated_at']}\n"
        f"{'-' * 40}\n"
        f"{memory['content']}\n"
    )
    path.write_text(text, encoding="utf-8")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS memories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            tags TEXT DEFAULT '',
            category TEXT DEFAULT 'genel',
            created_at TEXT DEFAULT (datetime('now', 'localtime')),
            updated_at TEXT DEFAULT (datetime('now', 'localtime'))
        )
        """
    )
    conn.commit()
    conn.close()
    TEXT_DIR.mkdir(exist_ok=True)


def add_memory(title, content, tags="", category="genel"):
    conn = get_connection()
    cur = conn.execute(
        "INSERT INTO memories (title, content, tags, category) VALUES (?, ?, ?, ?)",
        (title, content, tags, category),
    )
    conn.commit()
    new_id = cur.lastrowid
    conn.close()
    memory = get_memory(new_id)
    _write_text_file(memory)
    return memory


def list_memories(category=None):
    conn = get_connection()
    if category:
        rows = conn.execute(
            "SELECT * FROM memories WHERE category = ? ORDER BY created_at DESC",
            (category,),
        ).fetchall()
    else:
        rows = conn.execute("SELECT * FROM memories ORDER BY created_at DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def search_memories(query):
    conn = get_connection()
    like = f"%{query}%"
    rows = conn.execute(
        """
        SELECT * FROM memories
        WHERE title LIKE ? OR content LIKE ? OR tags LIKE ?
        ORDER BY created_at DESC
        """,
        (like, like, like),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_memory(memory_id):
    conn = get_connection()
    row = conn.execute("SELECT * FROM memories WHERE id = ?", (memory_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def update_memory(memory_id, title=None, content=None, tags=None, category=None):
    existing = get_memory(memory_id)
    if not existing:
        return None
    conn = get_connection()
    conn.execute(
        """
        UPDATE memories
        SET title = ?, content = ?, tags = ?, category = ?, updated_at = datetime('now', 'localtime')
        WHERE id = ?
        """,
        (
            title if title is not None else existing["title"],
            content if content is not None else existing["content"],
            tags if tags is not None else existing["tags"],
            category if category is not None else existing["category"],
            memory_id,
        ),
    )
    conn.commit()
    conn.close()
    memory = get_memory(memory_id)
    _write_text_file(memory)
    return memory


def delete_memory(memory_id):
    conn = get_connection()
    cur = conn.execute("DELETE FROM memories WHERE id = ?", (memory_id,))
    conn.commit()
    deleted = cur.rowcount > 0
    conn.close()
    if deleted:
        _remove_text_file(memory_id)
    return deleted
