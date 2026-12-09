"""키워드 순위와 벡터 순위를 합친 뒤 후보를 다시 평가합니다."""

import sqlite3
from collections import defaultdict

import sqlite_vec
from rank_bm25 import BM25Okapi

from models import embed, rerank
from read_pdf import bigrams, read_chunks

QUESTION = "종이팩 전용수거함이 없으면 우유팩은 어떻게 배출하나요?"
# RRF로 합친 순위에서 8개만 골라 BGE로 다시 평가합니다.
CANDIDATE_COUNT = 8
RRF_K = 60


def retrieve(query, *, question=None):
    # PDF 표를 품목·배출요령 단위로 읽고 페이지 번호를 보존한다.
    chunks = read_chunks()
    chunk_ids = list(chunks)
    texts = [chunk["text"] for chunk in chunks.values()]
    print(f"PDF에서 청크 {len(texts)}개를 읽었습니다. 임베딩을 계산합니다.", flush=True)

    # 같은 모델로 문서와 질문을 숫자 목록으로 바꾼다.
    vectors = embed([f"passage: {text}" for text in texts] + [f"query: {query}"])
    document_vectors, query_vector = vectors[:-1], vectors[-1]
    with sqlite3.connect(":memory:") as db:
        db.enable_load_extension(True)
        sqlite_vec.load(db)
        db.enable_load_extension(False)
        db.execute("CREATE TABLE chunks (id TEXT PRIMARY KEY, vector BLOB)")
        db.executemany("INSERT INTO chunks VALUES (?, ?)", zip(chunk_ids, document_vectors))
        semantic = db.execute(
            "SELECT id FROM chunks ORDER BY vec_distance_cosine(vector, ?), rowid",
            (query_vector,),
        ).fetchall()
    semantic_rank = [chunk_id for (chunk_id,) in semantic]

    # BM25는 질문과 청크에 함께 등장하는 글자 조각을 비교한다.
    bm25 = BM25Okapi([bigrams(text) for text in texts])
    keyword_scores = bm25.get_scores(bigrams(query))
    keyword_rank = [chunk_id for chunk_id, score in sorted(
        zip(chunk_ids, keyword_scores), key=lambda pair: -pair[1]
    ) if score > 0]

    # 순위가 높을수록 큰 값을 더한다. 두 검색에 모두 나온 청크는 두 번 더한다.
    rrf_scores = defaultdict(float)
    for ranking in (keyword_rank, semantic_rank):
        for rank, chunk_id in enumerate(ranking, start=1):
            rrf_scores[chunk_id] += 1 / (RRF_K + rank)
    hybrid = sorted(chunk_ids, key=lambda chunk_id: -rrf_scores[chunk_id])
    candidates = hybrid[:CANDIDATE_COUNT]

    # 같은 후보만 질문과 짝지어 다시 평가한다.
    print(f"상위 {len(candidates)}개를 재정렬합니다.", flush=True)
    pairs = [(question or query, chunks[chunk_id]["text"]) for chunk_id in candidates]
    scores = dict(zip(candidates, rerank(pairs)))
    reranked = sorted(candidates, key=scores.get, reverse=True)
    return {
        "question": query, "chunk_count": len(chunks), "keyword": keyword_rank,
        "semantic": semantic_rank, "hybrid": candidates, "rerank": reranked,
        "scores": scores, "chunks": {chunk_id: chunks[chunk_id] for chunk_id in candidates},
    }


def main():
    ranking = retrieve(QUESTION)
    candidates, reranked = ranking["hybrid"], ranking["rerank"]
    scores, chunks = ranking["scores"], ranking["chunks"]

    print(f"\n질문: {QUESTION}\n")
    print("청크       PDF 쪽    혼합 순위 → 재정렬 순위    BGE 점수")
    for before, chunk_id in enumerate(candidates, start=1):
        chunk = chunks[chunk_id]
        pages = "·".join(map(str, chunk["pages"]))
        after = reranked.index(chunk_id) + 1
        print(f"{chunk_id:9} {pages:9} {before:2} → {after:<2}                  {scores[chunk_id]:.3f}")
        print(f"  {chunk['text'][:140]}\n")

    first = chunks[reranked[0]]
    print("재정렬 1위 원문", f"(PDF {', '.join(map(str, first['pages']))}쪽)")
    print(first["text"])


if __name__ == "__main__":
    main()
