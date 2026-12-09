"""포인트 payload에 본문·쪽 번호·문서 속성을 넣고 검색 범위를 좁힙니다."""

from qdrant_client import models

from recycling import COLLECTION, QUESTION, load_rows, open_collection, query_points, query_vector


def show_result(label, hits):
    print(f"\n[{label}]")
    for rank, hit in enumerate(hits, 1):
        payload = hit.payload
        pages = "·".join(map(str, payload["page"]))
        print(f"{rank}위 point {hit.id} · 청크 {payload['chunk_id']} · PDF {pages}쪽 · 코사인 {hit.score:.3f}")
        print(f"payload | document_id={payload['document_id']} · access_level={payload['access_level']}")
        print(payload["text"])


def change_access(client, document_id):
    # 문서 등급을 바꾸려면 같은 document_id를 가진 포인트의 복사본을 모두 갱신합니다.
    document = models.FieldCondition(key="document_id", match=models.MatchValue(value=document_id))
    matching = models.Filter(must=[document])
    client.set_payload(COLLECTION, {"access_level": "instructor"}, points=matching, wait=True)
    instructor = models.FieldCondition(key="access_level", match=models.MatchValue(value="instructor"))
    updated = client.count(COLLECTION, count_filter=models.Filter(must=[document, instructor])).count
    assert updated == client.count(COLLECTION, count_filter=matching).count
    print(f"문서 등급 변경 실습 | {document_id} 포인트 {updated}개에 instructor 저장")


def main():
    rows = load_rows()
    question = query_vector()
    client = open_collection(rows)
    count = client.count(COLLECTION, exact=True).count
    print(f"{COLLECTION} 컬렉션에 포인트 {count}개 저장")
    print(QUESTION)
    hits = query_points(client, question, limit=3)
    show_result("실제 PDF · payload가 있는 벡터 검색", hits)

    # 이 메모는 수업용 가상 데이터입니다. 실제 PDF 43개는 모두 public입니다.
    fixture = ("training-note", "비공개 교육 예시용 메모", "8",
               next(vector for chunk_id, _, _, vector in rows if chunk_id == "8:8"))
    training = open_collection([*rows, fixture], restricted_id="training-note")
    on_page = models.FieldCondition(key="page", match=models.MatchValue(value=8))
    public = models.FieldCondition(key="access_level", match=models.MatchValue(value="public"))
    page_only = models.Filter(must=[on_page])
    public_only = models.Filter(must=[on_page, public])

    all_hits = query_points(training, question, limit=len(rows) + 1, filters=page_only)
    public_hits = query_points(training, question, limit=len(rows) + 1, filters=public_only)
    assert {hit.payload["chunk_id"] for hit in all_hits} - {
        hit.payload["chunk_id"] for hit in public_hits
    } == {"training-note"}
    print(f"\n가상 권한 실습 · PDF 8쪽 조건 {len(all_hits)}개 · public 조건 추가 {len(public_hits)}개")
    change_access(client, hits[0].payload["document_id"])


if __name__ == "__main__":
    main()
