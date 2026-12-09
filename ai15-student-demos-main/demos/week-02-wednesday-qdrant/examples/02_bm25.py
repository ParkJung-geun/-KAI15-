"""질문과 청크에 함께 나온 글자 조각을 BM25로 채점합니다."""

from recycling import QUESTION, bigrams, bm25_scores, load_rows


def main():
    ranking = bm25_scores(load_rows())
    print(QUESTION)
    print("질문 조각 |", " · ".join(bigrams(QUESTION)))
    print(f"BM25 점수가 양수인 청크 {len(ranking)}개")
    for rank, (chunk_id, score) in enumerate(ranking, 1):
        print(f"{rank}위 {chunk_id} · BM25 {score:.3f}")


if __name__ == "__main__":
    main()
