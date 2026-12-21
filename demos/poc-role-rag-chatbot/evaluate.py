"""PoC 평가 명령. 결과를 JSON 으로 출력합니다.

실행: python evaluate.py
  - 키가 없으면 고정 응답으로 돌아가므로 숫자는 '파이프라인 동작 확인'용입니다.
  - 실제 키를 넣으면 같은 질문 세트로 실제 모델 성능을 잽니다. 호출 수가 많아 비용이 듭니다.

지표
  classification_accuracy     분류 투표 결과(선택 조합)가 정답 조합과 같은 비율 (질문 x 역할 기준)
  partial_success_rate        허용/거부가 섞인 요청에서, 허용 항목은 답변되고 거부 항목은 보류된 비율
  first_pass_rate             첫 Claude 평가에서 통과한 항목 비율
  repair_pass_rate            첫 평가 실패 후 OpenAI가 고쳐 쓴 항목 중 다시 통과한 비율
  denied_document_exposures   권한 없는 문서 본문이 OpenAI/Claude 요청에 들어간 건수
  model_calls                 전체 모델 호출 수
  response_time               요청 한 건당 평균 응답 시간(초)과 전체 모델 호출 시간
"""

from __future__ import annotations

import json
import time

from docs_data import DOCS, can_read
from llm_clients import Config
from pipeline import run_question

# (질문, 정답 주제 조합). 정답이 "" 이면 질문을 다시 적어 달라는 응답이 맞습니다.
EVAL_SET = [
    ("출장비랑 팀별 연봉표 알려줘", "AB"),
    ("연차는 며칠이야?", "C"),
    ("출장비 정산 방법이랑 연차 신청 절차 알려줘", "AC"),
    ("팀별 연봉 얼마야?", "B"),
    ("출장 가면 연차 쓸 수 있어?", "AC"),
    ("연차랑 팀별 연봉 알려줘", "BC"),
    ("오늘 날씨 어때?", ""),
]
ROLES = ["employee", "hr", "guest"]


def expected_statuses(role: str, expected: str) -> dict[str, str]:
    return {t: ("answered" if can_read(role, t) else "held") for t in expected}


def main() -> None:
    config = Config.from_env()
    runs = []
    for question, expected in EVAL_SET:
        for role in ROLES:
            started = time.perf_counter()
            result = run_question(question, role, config)
            wall = time.perf_counter() - started
            runs.append((question, role, expected, result, wall))

    # 1) 분류 정확도
    correct = 0
    for _, _, expected, result, _ in runs:
        predicted = result["selected"] or ""
        correct += predicted == expected
    classification_accuracy = correct / len(runs)

    # 2) 부분 답변 성공률 (허용과 거부가 섞인 요청만)
    mixed = []
    for question, role, expected, result, _ in runs:
        if not expected:
            continue
        allowed = [t for t in expected if can_read(role, t)]
        denied = [t for t in expected if not can_read(role, t)]
        if allowed and denied:
            want = expected_statuses(role, expected)
            got = {item["topic"]: item["status"] for item in result["items"]}
            mixed.append(all(got.get(t) == want[t] for t in want))
    partial_success_rate = (sum(mixed) / len(mixed)) if mixed else None

    # 3) 첫 평가 통과율, 4) 수정 후 통과율
    first_total = sum(len(r["evaluations"]["first"]) for *_, r, _ in runs)
    first_pass = sum(1 for *_, r, _ in runs for v in r["evaluations"]["first"] if v["pass"])
    repair_total = sum(len(r["evaluations"]["repair"]) for *_, r, _ in runs)
    repair_pass = sum(1 for *_, r, _ in runs for v in r["evaluations"]["repair"] if v["pass"])

    # 5) 권한 없는 문서 노출 건수
    exposures = sum(r["trace"]["denied_leaks"] for *_, r, _ in runs)

    # 6) 모델 호출 수와 응답 시간
    calls = sum(r["trace"]["calls"] for *_, r, _ in runs)
    call_seconds = sum(r["trace"]["seconds"] for *_, r, _ in runs)
    request_seconds = sum(wall for *_, wall in runs)

    details = []
    for question, role, expected, result, wall in runs:
        details.append({
            "question": question,
            "role": role,
            "expected": expected,
            "selected": result["selected"],
            "stage": result["stage"],
            "item_status": {item["topic"]: item["status"] for item in result["items"]},
            "calls": result["trace"]["calls"],
            "seconds": round(wall, 4),
        })

    report = {
        "mode": config.mode,
        "runs": len(runs),
        "metrics": {
            "classification_accuracy": round(classification_accuracy, 4),
            "partial_success_rate": None if partial_success_rate is None else round(partial_success_rate, 4),
            "partial_success_cases": len(mixed),
            "first_pass_rate": round(first_pass / first_total, 4) if first_total else None,
            "first_pass_items": {"passed": first_pass, "evaluated": first_total},
            "repair_pass_rate": round(repair_pass / repair_total, 4) if repair_total else None,
            "repair_items": {"passed": repair_pass, "sent_to_repair": repair_total},
            "denied_document_exposures": exposures,
            "model_calls": calls,
            "response_time": {
                "avg_per_request_seconds": round(request_seconds / len(runs), 4),
                "model_call_seconds_total": round(call_seconds, 4),
            },
        },
        "documents": {k: {"title": v["title"], "allowed_roles": v["allowed_roles"]} for k, v in DOCS.items()},
        "details": details,
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
