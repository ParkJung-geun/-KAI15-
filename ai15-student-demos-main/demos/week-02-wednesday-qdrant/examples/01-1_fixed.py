"""PDF 8쪽의 글을 같은 글자 수로 자르고 검색합니다."""

from recycling import open_pdf, show_chunk_search

WIDTH = 160


def main():
    with open_pdf() as pdf:
        text = " ".join(pdf.pages[7].extract_text().split())

    # 0, 160, 320, …에서 새 청크를 시작합니다. 끝 인덱스는 포함하지 않습니다.
    chunks = []
    for start in range(0, len(text), WIDTH):
        end = min(start + WIDTH, len(text))
        chunks.append((f"8:fixed-{len(chunks) + 1}", text[start:end], "8"))
        print(f"[{start}:{end}] {text[start:end]}")

    show_chunk_search(chunks)


if __name__ == "__main__":
    main()
