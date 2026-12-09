import json
import sqlite3

import sqlite_vec

if __package__:
    from ._paths import DB_PATH
else:
    from _paths import DB_PATH

from models import embed

question_vector = embed(["query: 튀김하고 남은 식용유는 어디에 버려요?"])[0]

with sqlite3.connect(":memory:", uri=True) as db:
    db.enable_load_extension(True)
    sqlite_vec.load(db)
    db.enable_load_extension(False)

    # 02번에서 저장한 벡터 두 개를 읽기 전용으로 가져와 연습합니다.
    db.execute("ATTACH DATABASE ? AS source", (f"{DB_PATH.as_uri()}?mode=ro",))
    db.execute(
        "CREATE TABLE demo_chunks (id TEXT, pages TEXT, vector BLOB, access_level INTEGER)"
    )
    db.executemany(
        "INSERT INTO demo_chunks SELECT id, pages, vector, ? FROM source.chunks WHERE id = ?",
        [(0, "8:8"), (1, "3:2")],  # 0은 공개, 1은 강사 전용으로 가정합니다.
    )

    # 실제 서비스에서는 로그인한 사용자의 권한을 서버에서 가져옵니다.
    for role, user_level in [("공개 사용자", 0), ("강사", 1)]:
        rows = db.execute(
            "SELECT id, pages, access_level, vec_to_json(vector) FROM demo_chunks "
            "WHERE access_level <= ? "
            "ORDER BY vec_distance_cosine(vector, ?), id",
            (user_level, question_vector),
        ).fetchall()
        print(f"[{role} · 권한 {user_level}]")
        for chunk_id, pages, access_level, vector_json in rows:
            vector = json.loads(vector_json)
            preview = ", ".join(f"{value:.4f}" for value in vector[:5])
            print(f"{chunk_id} · {pages}쪽 · 권한 {access_level} · {len(vector)}차원")
            print(f"벡터 [{preview}, …]")
