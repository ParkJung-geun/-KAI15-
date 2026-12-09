from struct import unpack

import pdfplumber

if not __package__:
    import _paths  # 파일을 직접 실행할 때 공통 모듈의 위치를 잡습니다.

from models import embed
from read_pdf import PDF

with pdfplumber.open(PDF) as pdf:
    # PDF 8쪽에서 폐식용유 행을 고릅니다. 목록의 번호는 0부터 시작합니다.
    row = pdf.pages[7].extract_table()[8]

# 빈 칸을 빼고 품목과 배출 요령을 한 덩어리로 묶습니다.
chunk = " ".join(cell for cell in row if cell)
# E5에서 문서 입력 앞에는 passage:를 붙입니다.
vector = embed([f"passage: {chunk}"])[0]
# 벡터 DB에 저장하는 바이트를 화면에 보여 줄 실수 배열로 바꿉니다.
numbers = list(unpack(f"{len(vector) // 4}f", vector))

print("PDF 8쪽 · 폐식용유 청크")
print(chunk)
print(f"임베딩 · {len(numbers)}차원")
print([round(value, 4) for value in numbers])
