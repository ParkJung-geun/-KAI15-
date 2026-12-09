import sqlite3

if __package__:
    from ._paths import DB_PATH
else:
    from _paths import DB_PATH

from models import embed
from read_pdf import read_chunks

chunks = read_chunks()
# DB에 넣을 청크마다 벡터 하나를 만듭니다.
vectors = embed([f"passage: {chunk['text']}" for chunk in chunks.values()])

with sqlite3.connect(DB_PATH) as db:
    # 본문과 쪽도 함께 저장하면 검색 결과에서 원문을 확인할 수 있습니다.
    db.execute("CREATE TABLE IF NOT EXISTS chunks (id TEXT PRIMARY KEY, text TEXT, pages TEXT, vector BLOB)")
    for (chunk_id, chunk), vector in zip(chunks.items(), vectors, strict=True):
        pages = ", ".join(map(str, chunk["pages"]))
        db.execute("INSERT OR REPLACE INTO chunks VALUES (?, ?, ?, ?)",
                   (chunk_id, chunk["text"], pages, vector))
    print(f"SQLite에 청크 {db.execute('SELECT COUNT(*) FROM chunks').fetchone()[0]}개 저장")
