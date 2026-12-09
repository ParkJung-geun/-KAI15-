# 질문: 튀김하고 남은 식용유는 어디에 버려요?
# PDF 8쪽의 안내를 수업용으로 줄인 문장입니다.
document = "이물질이 섞이지 않게 모아 전용수거함에 배출합니다."
draft = "이물질이 섞이지 않게 모아"

has_evidence = draft in document  # 초안과 같은 문구가 근거에 있나요?
has_location = "전용수거함" in draft  # 질문에서 물어본 장소가 있나요?
if has_evidence and has_location:
    print(draft)
else:
    print("답변 보류")
