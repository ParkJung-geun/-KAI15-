import sqlite3

import sqlite_vec

if __package__:
    from ._paths import DB_PATH
else:
    from _paths import DB_PATH

from models import embed

QUESTION = "튀김하고 남은 식용유는 어디에 버려요?"
TOP_K = 3  # 1이나 5로 바꿔 몇 개의 청크가 나오는지 비교합니다.
PAGE = None  # 8로 바꾸면 PDF 8쪽에 걸친 청크만 검색합니다.
MAX_DISTANCE = 0.150  # 이 실습에서 비교할 코사인 거리 상한입니다.


def search(question, k=TOP_K, *, page=None):
    # 문서와 같은 E5를 쓰되 질문에는 query:를 붙입니다.
    vector = embed([f"query: {question}"])[0]
    with sqlite3.connect(f"{DB_PATH.as_uri()}?mode=ro", uri=True) as db:
        db.enable_load_extension(True)
        sqlite_vec.load(db)
        db.enable_load_extension(False)
        # 쪽 범위를 먼저 좁히고, 그 안에서 가까운 청크를 k개 고릅니다.
        # 쪽 번호 양쪽에 쉼표를 붙여 8과 18을 구분합니다.
        return db.execute(
            "SELECT id, text, pages, vec_distance_cosine(vector, ?) AS distance "
            "FROM chunks WHERE (? IS NULL OR (', ' || pages || ', ') LIKE ?) "
            "ORDER BY distance, id LIMIT ?", (vector, page, f"%, {page}, %", k)
        ).fetchall()


if __name__ == "__main__":
    print(f"질문: {QUESTION}")
    matches = search(QUESTION, TOP_K, page=PAGE)
    # 각 결과의 네 번째 값이 거리입니다. 작을수록 질문과 가깝습니다.
    accepted = [row for row in matches if row[3] <= MAX_DISTANCE]
    print(f"후보 {len(matches)}개 → 거리 {MAX_DISTANCE:.3f} 이하 {len(accepted)}개")
    for rank, (chunk_id, text, pages, distance) in enumerate(matches, start=1):
        print(f"\n{rank}위 · {chunk_id} · PDF {pages}쪽 · 거리 {distance:.3f}")
        print(text)  # 답에 쓸 근거가 있는지 청크의 원문을 읽어 봅니다.
