"""질문 -> 분류 투표 -> 권한 확인 -> 답변 -> 평가 -> (실패 항목만) 수정 -> 평가.

권한 확인은 서버에서만 합니다. 권한 없는 문서의 본문과 출처는 OpenAI/Claude 로 보내지 않습니다.
"""

from __future__ import annotations

from docs_data import DOCS, ROLES, allowed_chunks, split_by_permission
from llm_clients import Config, LLMError, Trace, classify_once, draft_answers, evaluate_answers

VALID_TOPICS = set(DOCS)
VOTE_COUNT = 3


def parse_vote(obj: dict | None) -> str | None:
    """분류 결과 {"topics": [...]}를 'AB' 같은 정렬된 조합 키로 바꿉니다. 잘못되면 None."""
    if not isinstance(obj, dict):
        return None
    topics = obj.get("topics")
    if not isinstance(topics, list) or not all(isinstance(t, str) for t in topics):
        return None
    cleaned = {t.strip().upper() for t in topics}
    if not cleaned <= VALID_TOPICS:
        return None
    return "".join(sorted(cleaned))


def pick_combo(keys: list[str | None]) -> tuple[str | None, dict[str, int]]:
    """AB, BA 는 같은 조합으로 셉니다. 두 표 이상 얻은 조합만 선택합니다.
    같은 조합이 두 표를 얻지 못하면 (None, 집계)를 돌려줍니다."""
    tally: dict[str, int] = {}
    for key in keys:
        if key is not None:
            canonical = "".join(sorted(key))  # BA 와 AB 를 같은 조합으로 봅니다.
            tally[canonical] = tally.get(canonical, 0) + 1
    winners = [k for k, n in tally.items() if n >= 2]
    if not winners:
        return None, tally
    best = max(winners, key=lambda k: tally[k])
    return best, tally


def _title(topic: str) -> str:
    return DOCS[topic]["title"]


def _held(topic: str, reason: str, status_code: str) -> dict:
    return {
        "topic": topic,
        "title": _title(topic),
        "status": "held",
        "status_code": status_code,
        "reason": reason,
        "answer": None,
        "sources": [],
    }


def _server_source_check(item: dict, topic: str, valid_ids: set[str]) -> bool:
    sources = item.get("source_ids") or []
    return bool(sources) and all(s in valid_ids for s in sources) and all(
        s.startswith(f"{topic}-") for s in sources
    )


def _evaluate_items(config: Config, question: str, evidence: list, items: list[dict],
                    trace: Trace, purpose: str) -> tuple[dict[str, dict], str | None]:
    """항목별 판정을 돌려줍니다. 평가 호출 자체가 실패하면 (빈 결과, 오류 문장)."""
    try:
        raw = evaluate_answers(config, question, evidence, items, trace, purpose=purpose)
    except LLMError as error:
        return {}, f"평가 불가: {error}"
    rows = raw.get("evaluations") if isinstance(raw, dict) else None
    if not isinstance(rows, list):
        return {}, "평가 불가: 평가 JSON 형식이 맞지 않습니다."
    valid_ids_by_topic = {}
    for cid, topic, _ in evidence:
        valid_ids_by_topic.setdefault(topic, set()).add(cid)
    by_topic = {}
    for row in rows:
        if not isinstance(row, dict) or row.get("topic") not in VALID_TOPICS:
            continue
        topic = row["topic"]
        item = next((i for i in items if i["topic"] == topic), None)
        server_ok = item is not None and _server_source_check(item, topic, valid_ids_by_topic.get(topic, set()))
        passed = bool(row.get("answered")) and bool(row.get("grounded")) and bool(row.get("sources_ok")) and server_ok
        by_topic[topic] = {
            "topic": topic,
            "answered": bool(row.get("answered")),
            "grounded": bool(row.get("grounded")),
            "sources_ok": bool(row.get("sources_ok")),
            "server_sources_ok": server_ok,
            "pass": passed,
            "feedback": str(row.get("feedback") or ""),
        }
    return by_topic, None


def run_question(question: str, role: str, config: Config) -> dict:
    if role not in ROLES:
        raise ValueError(f"알 수 없는 역할: {role}")
    question = question.strip()
    trace = Trace()
    result: dict = {
        "question": question,
        "role": role,
        "role_label": ROLES[role],
        "mode": config.mode,
        "votes": [],
        "tally": {},
        "selected": None,
        "stage": "",
        "message": "",
        "items": [],
        "final_answer": "",
        "evaluations": {"first": [], "repair": []},
    }
    if not question:
        result["stage"] = "empty"
        result["message"] = "질문을 입력해 주세요."
        return result

    # 1) 분류 투표: 같은 질문을 세 번 분류합니다.
    keys = []
    for _ in range(VOTE_COUNT):
        try:
            raw = classify_once(config, question, trace)
            error = None
        except LLMError as exc:
            raw, error = None, str(exc)
        key = parse_vote(raw)
        keys.append(key)
        result["votes"].append({"raw": raw, "key": key, "error": error})
    selected, tally = pick_combo(keys)
    result["tally"] = tally
    result["selected"] = selected
    if selected is None or selected == "":
        result["stage"] = "rewrite"
        result["message"] = (
            "같은 주제 조합이 두 표를 얻지 못했습니다. 질문을 조금 더 구체적으로 다시 적어 주세요."
            if selected is None else
            "관련 주제를 찾지 못했습니다. 질문을 다시 적어 주세요."
        )
        result["trace"] = _trace_summary(trace, set())
        return result

    topics = list(selected)

    # 2) 서버에서 권한 확인. 권한 없는 주제는 여기서 보류가 확정됩니다.
    allowed, denied = split_by_permission(role, topics)
    items: dict[str, dict] = {}
    for topic in denied:
        items[topic] = _held(
            topic,
            f"{ROLES[role]} 역할은 '{_title(topic)}'를 열람할 수 없어 답변을 보류합니다.",
            "permission",
        )

    denied_bodies = [body for topic in denied for _, body in DOCS[topic]["chunks"]]

    if not allowed:
        result["stage"] = "no_permission"
        result["message"] = "요청한 항목을 이 역할로는 답변할 수 없습니다. 답변 생성과 평가를 건너뜁니다."
        result["items"] = [items[t] for t in topics]
        result["final_answer"] = ""
        result["trace"] = _trace_summary(trace, set(denied_bodies))
        return result

    evidence = allowed_chunks(role, allowed)

    # 3) 허용된 근거만 가지고 OpenAI 초안 작성.
    try:
        draft = draft_answers(config, question, evidence, trace)
        draft_items = _draft_items(draft, allowed)
    except LLMError as error:
        for topic in allowed:
            items[topic] = _held(topic, f"답변 생성 실패: {error}", "draft_failed")
        return _finish(result, items, topics, trace, denied_bodies, stage="draft_failed")

    missing = [t for t in allowed if t not in draft_items]
    for topic in missing:
        items[topic] = _held(topic, "초안에 해당 항목이 없습니다.", "draft_missing")
    evaluate_targets = [draft_items[t] for t in allowed if t in draft_items]

    # 4) Claude 평가.
    verdicts, error = _evaluate_items(config, question, evidence, evaluate_targets, trace, "evaluate")
    result["evaluations"]["first"] = list(verdicts.values())
    if error:
        for topic in draft_items:
            items[topic] = _held(topic, error, "eval_failed")
        return _finish(result, items, topics, trace, denied_bodies, stage="eval_failed")

    first_pass: dict[str, dict] = {}
    failed: list[str] = []
    for topic in draft_items:
        verdict = verdicts.get(topic)
        if verdict is None:
            verdict = {"topic": topic, "pass": False, "feedback": "평가 결과 누락", "answered": False,
                       "grounded": False, "sources_ok": False, "server_sources_ok": False}
            verdicts[topic] = verdict
        if verdict["pass"]:
            first_pass[topic] = draft_items[topic]
        else:
            failed.append(topic)

    # 5) 실패 항목만 OpenAI가 한 번 고쳐 쓰고, Claude가 다시 평가합니다.
    repaired_pass: dict[str, dict] = {}
    repair_verdicts: dict[str, dict] = {}
    if failed:
        feedback = {
            t: {
                "previous_answer": draft_items[t].get("answer"),
                "previous_source_ids": draft_items[t].get("source_ids"),
                "feedback": verdicts[t]["feedback"],
            }
            for t in failed
        }
        try:
            repaired = draft_answers(config, question, evidence, trace, feedback=feedback)
            repaired_items = _draft_items(repaired, failed)
        except LLMError as error_msg:
            repaired_items = {}
            for topic in failed:
                items[topic] = _held(topic, f"수정 실패: {error_msg}", "repair_failed")
        targets = [repaired_items[t] for t in failed if t in repaired_items]
        for topic in failed:
            if topic not in repaired_items and topic not in items:
                items[topic] = _held(topic, "수정 초안에 해당 항목이 없습니다.", "repair_missing")
        if targets:
            repair_verdicts, eval_error = _evaluate_items(
                config, question, evidence, targets, trace, "evaluate_repair")
            result["evaluations"]["repair"] = list(repair_verdicts.values())
            for topic in failed:
                if topic not in repaired_items:
                    continue
                if eval_error:
                    items[topic] = _held(topic, eval_error, "repair_eval_failed")
                    continue
                verdict = repair_verdicts.get(topic)
                if verdict and verdict["pass"]:
                    repaired_pass[topic] = repaired_items[topic]
                else:
                    reason = (verdict or {}).get("feedback") or "평가 결과 누락"
                    items[topic] = _held(topic, f"수정 후에도 평가 실패: {reason}", "repair_rejected")

    # 최종 항목 구성. 먼저 통과한 항목은 그대로 둡니다.
    for topic, item in first_pass.items():
        items[topic] = _answered(topic, item, repaired=False)
    for topic, item in repaired_pass.items():
        items[topic] = _answered(topic, item, repaired=True)

    return _finish(result, items, topics, trace, denied_bodies, stage="answered")


def _draft_items(draft: dict, wanted: list[str]) -> dict[str, dict]:
    rows = draft.get("items") if isinstance(draft, dict) else None
    if not isinstance(rows, list):
        raise LLMError("초안 JSON 형식이 맞지 않습니다.")
    out = {}
    for row in rows:
        if isinstance(row, dict) and row.get("topic") in wanted:
            sources = row.get("source_ids")
            out[row["topic"]] = {
                "topic": row["topic"],
                "answer": str(row.get("answer") or ""),
                "source_ids": [str(s) for s in sources] if isinstance(sources, list) else [],
            }
    return out


def _answered(topic: str, item: dict, repaired: bool) -> dict:
    return {
        "topic": topic,
        "title": _title(topic),
        "status": "answered",
        "status_code": "repaired" if repaired else "first_pass",
        "reason": "수정 후 통과" if repaired else "첫 평가 통과",
        "answer": item["answer"],
        "sources": item["source_ids"],
    }


def _finish(result: dict, items: dict[str, dict], topics: list[str], trace: Trace,
            denied_bodies: list[str], stage: str) -> dict:
    ordered = []
    for topic in topics:
        if topic in items:
            ordered.append(items[topic])
        else:
            ordered.append(_held(topic, "처리되지 않은 항목입니다.", "unprocessed"))
    result["items"] = ordered
    result["stage"] = stage
    lines = []
    for item in ordered:
        if item["status"] == "answered":
            lines.append(f"[{item['topic']} {item['title']}] {item['answer']} (출처: {', '.join(item['sources'])})")
        else:
            lines.append(f"[{item['topic']} {item['title']}] 보류: {item['reason']}")
    result["final_answer"] = "\n".join(lines)
    result["message"] = "" if stage == "answered" else stage
    result["trace"] = _trace_summary(trace, set(denied_bodies))
    return result


def _trace_summary(trace: Trace, denied_bodies: set[str]) -> dict:
    """UI 와 평가 명령에 쓸 요약. 보낸 문자열 원문은 응답에 넣지 않습니다."""
    leaks = 0
    for call in trace.calls:
        leaks += sum(1 for body in denied_bodies if body and body in call["payload"])
    return {
        "calls": trace.count,
        "seconds": round(trace.seconds, 4),
        "mocked": all(c["mocked"] for c in trace.calls) if trace.calls else True,
        "by_purpose": [
            {"provider": c["provider"], "purpose": c["purpose"], "seconds": round(c["seconds"], 4)}
            for c in trace.calls
        ],
        "denied_leaks": leaks,
    }
