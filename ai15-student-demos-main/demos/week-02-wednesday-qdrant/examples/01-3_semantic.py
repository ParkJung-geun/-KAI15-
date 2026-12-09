"""PDF 8쪽 비고의 이웃 문장끼리 비교해 주제가 바뀌는 곳을 찾습니다."""

from argparse import ArgumentParser
from math import fsum

from recycling import infer, note_paragraphs, open_pdf, show_chunk_search

THRESHOLD = 0.75


def main(threshold):
    with open_pdf() as pdf:
        # 이 PDF의 비고는 번호 하나에 배출 지침 한 문장(또는 한 문장 분량)이 있습니다.
        _, sentences = note_paragraphs(pdf.pages[7].extract_text())

    # E5 벡터의 길이는 1입니다. 대응하는 값을 곱해 더하면 코사인 유사도입니다.
    vectors = infer("e5", [f"passage: {text}" for text in sentences])
    scores = [fsum(a * b for a, b in zip(left, right, strict=True))
              for left, right in zip(vectors[:-1], vectors[1:], strict=True)]
    groups, start = [], 0
    for index, score in enumerate(scores, start=1):
        if score < threshold:
            groups.append(sentences[start:index])
            start = index
    groups.append(sentences[start:])

    print("[8쪽 · 비고 원문]")
    for number, text in enumerate(sentences, 1):
        print(f"{number}. {text}")
    print(f"\n[이웃 문장 유사도 · 임계값 {threshold:g} · 기본값 {THRESHOLD:g}]")
    for number, score in enumerate(scores, 1):
        decision = "분할" if score < threshold else "유지"
        print(f"문장 {number} ↔ {number + 1} | {score:.3f} | {decision}")
    print(f"최종 청크 {len(groups)}개")

    chunks = [(f"8:semantic-{i}", " ".join(group), "8") for i, group in enumerate(groups, 1)]
    show_chunk_search(chunks)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--threshold", type=float, default=THRESHOLD,
                        help="분할 기준이 되는 코사인 유사도 (기본값 %(default)s)")
    args = parser.parse_args()
    if not -1 <= args.threshold <= 1:
        parser.error("--threshold는 -1 이상 1 이하로 입력하세요.")
    main(args.threshold)
