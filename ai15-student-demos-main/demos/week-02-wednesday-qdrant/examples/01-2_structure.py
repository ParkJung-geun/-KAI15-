"""PDF 8쪽은 표 행으로, 7쪽은 제목 아래 번호가 붙은 문단으로 나눕니다."""

from recycling import note_paragraphs, open_pdf, read_chunks, show_chunk_search


def main():
    with open_pdf() as pdf:
        page = pdf.pages[6]
        assert not page.extract_tables(), "7쪽은 표가 없는 비고 페이지입니다."
        title, paragraphs = note_paragraphs(page.extract_text())

    # 화요일 파서가 읽은 표의 한 행에 품목과 배출요령이 함께 들어 있습니다.
    rows = [(key, row["text"], "8") for key, row in read_chunks().items() if row["pages"] == [8]]
    print("[8쪽 · 표 행]")
    for key, text, _ in rows:
        print(f"{key} | {text}")
    show_chunk_search(rows)

    # 줄바꿈은 이어 붙이고 번호가 붙은 문단마다 제목을 남깁니다.
    notes = [(f"7:note-{i}", f"{title} {i}. {text}", "7")
             for i, text in enumerate(paragraphs, 1)]
    print("\n[7쪽 · 제목과 문단]")
    for key, text, _ in notes:
        print(f"{key} | {text}")
    show_chunk_search(notes, question="무색 PET병은 어떤 봉투에 담아요?")


if __name__ == "__main__":
    main()
