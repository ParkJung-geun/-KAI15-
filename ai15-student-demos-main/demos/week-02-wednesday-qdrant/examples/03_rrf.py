"""BM25 순위와 Qdrant 벡터 순위를 합쳐 후보 8개를 고릅니다."""

from recycling import QUESTION, bm25_scores, fuse, load_rows, vector_ranking


def main():
    rows = load_rows()
    # 점수의 범위가 서로 달라 순위만 합칩니다.
    vector_rank = vector_ranking(rows)
    bm25_rank = [chunk_id for chunk_id, _ in bm25_scores(rows)]
    candidates = fuse(bm25_rank, vector_rank)
    bm25_position = {chunk_id: rank for rank, chunk_id in enumerate(bm25_rank, 1)}
    vector_position = {chunk_id: rank for rank, chunk_id in enumerate(vector_rank, 1)}
    print(QUESTION)
    print(f"BM25 {len(bm25_rank)}개 · 벡터 {len(vector_rank)}개 · RRF 후보 {len(candidates)}개")
    print("RRF   청크    BM25   벡터")
    for rank, chunk_id in enumerate(candidates, 1):
        print(f"{rank:>3}   {chunk_id:<7} {bm25_position.get(chunk_id, '—'):>3}   "
              f"{vector_position[chunk_id]:>4}")


if __name__ == "__main__":
    main()
