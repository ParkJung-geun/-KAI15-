import re
from pathlib import Path

import pdfplumber
import pymupdf

PDF = Path(__file__).with_name("recycling.pdf")


def read_chunks():
    chunks = {}
    category = subcategory = ""
    with pdfplumber.open(PDF) as pdf:
        for page_number, page in enumerate(pdf.pages, start=1):
            tables = page.extract_tables()
            if not tables:
                continue

            # 별표 1의 같은 품목을 여러 행에 걸쳐 표시하는 셀은 빈칸으로 읽힌다.
            section = "품목별 배출" if page_number <= 5 else "통합 배출"
            if page_number == 8:
                section = "기타 재활용가능자원"
            for row_number, row in enumerate(tables[0][1:], start=1):
                # PDF 3쪽과 5쪽의 첫 행은 앞 페이지에서 이어지는 배출요령이다.
                if page_number in (3, 5) and row_number == 1:
                    previous_id = {3: "2:4", 5: "4:4"}[page_number]
                    continuation = " ".join(row[-1].split())
                    chunks[previous_id]["text"] += " " + continuation
                    chunks[previous_id]["pages"].append(page_number)
                    chunks[previous_id]["sources"][page_number] = continuation
                    continue

                category = row[0] or category
                cells = [category, *row[1:]]
                if page_number == 6:
                    subcategory = row[1] or subcategory
                    cells[1] = subcategory

                text = " ".join(" ".join(cell.split()) for cell in cells if cell)
                source_text = " ".join(" ".join(cell.split()) for cell in row if cell)
                chunk_id = f"{page_number}:{row_number}"
                chunks[chunk_id] = {
                    "pages": [page_number], "text": f"{section} | {text}", "sources": {page_number: source_text},
                }

    # 7쪽은 표 대신 6쪽 통합 배출에 붙는 비고다. PDF의 읽기 순서로 뽑는다.
    with pymupdf.open(PDF) as pdf:
        note = " ".join(pdf[6].get_text(sort=True).split())
    chunks["7:note"] = {"pages": [7], "text": f"통합 배출 비고 | {note}", "sources": {7: note}}
    return chunks


def bigrams(text):
    letters = "".join(re.findall(r"[가-힣A-Za-z0-9]+", text.lower()))
    return [letters[i:i + 2] for i in range(len(letters) - 1)]


if __name__ == "__main__":
    with pdfplumber.open(PDF) as pdf:
        for page_number, page in enumerate(pdf.pages, start=1):
            text = page.extract_text() or ""
            print(f"{page_number}쪽 | {len(text)}자 | {' '.join(text.split())[:75]}")

    chunks = read_chunks()
    print(f"\n검색용 청크 {len(chunks)}개")
    print("1:2", chunks["1:2"])
