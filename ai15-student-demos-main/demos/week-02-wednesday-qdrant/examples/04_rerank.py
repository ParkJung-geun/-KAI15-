"""RRF 후보 8개를 BGE로 다시 채점하고 순위 변화를 확인합니다."""

from recycling import QUESTION, bm25_scores, fuse, load_rows, rerank, vector_ranking


def main():
    rows = load_rows()
    bm25_rank = [chunk_id for chunk_id, _ in bm25_scores(rows)]
    candidates = fuse(bm25_rank, vector_ranking(rows))
    texts = {chunk_id: text for chunk_id, text, _, _ in rows}

    # BGE에는 벡터 대신 질문과 후보 본문을 짝지어 넣습니다.
    pairs = [(QUESTION, texts[chunk_id]) for chunk_id in candidates]
    scores = zip(candidates, rerank(pairs), strict=True)
    ranked = sorted(scores, key=lambda pair: (-pair[1], pair[0]))
    print(QUESTION)
    print("RRF 순서 |", " → ".join(candidates))
    print("BGE 순서 |", " → ".join(chunk_id for chunk_id, _ in ranked))
    for rank, (chunk_id, score) in enumerate(ranked[:3], 1):
        print(f"{rank}위 {chunk_id} · RRF {candidates.index(chunk_id) + 1}위 · BGE {score:.3f}")
    print("BGE 1위 원문 |", texts[ranked[0][0]])


if __name__ == "__main__":
    main()
