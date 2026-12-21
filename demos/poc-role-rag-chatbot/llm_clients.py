"""OpenAI / Claude 호출 래퍼.

- 표준 라이브러리 urllib 만 씁니다. pip 설치가 필요 없습니다.
- 환경변수 OPENAI_API_KEY, ANTHROPIC_API_KEY 가 없으면 같은 자리에서 고정 응답을 돌려줍니다.
- 모든 호출은 Trace 에 기록됩니다. 보낸 문자열(payload)을 남겨 권한 없는 본문이 나갔는지 검사합니다.
"""

from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field

from docs_data import DOCS, TOPIC_LABELS

OPENAI_URL = "https://api.openai.com/v1/chat/completions"
ANTHROPIC_URL = "https://api.anthropic.com/v1/messages"


class LLMError(Exception):
    """호출 실패 또는 JSON 파싱 실패."""


@dataclass
class Config:
    openai_key: str | None
    anthropic_key: str | None
    openai_model: str
    anthropic_model: str

    @classmethod
    def from_env(cls) -> "Config":
        return cls(
            openai_key=os.environ.get("OPENAI_API_KEY") or None,
            anthropic_key=os.environ.get("ANTHROPIC_API_KEY") or None,
            openai_model=os.environ.get("OPENAI_MODEL", "gpt-4.1-mini"),
            anthropic_model=os.environ.get("ANTHROPIC_MODEL", "claude-sonnet-5-5"),
        )

    @property
    def mode(self) -> str:
        if self.openai_key and self.anthropic_key:
            return "실제 API"
        if self.openai_key or self.anthropic_key:
            return "일부 고정 응답"
        return "고정 응답 데모"


@dataclass
class Trace:
    """모델 호출 기록. 호출 수, 응답 시간, 보낸 문자열을 남깁니다."""

    calls: list[dict] = field(default_factory=list)

    def add(self, provider: str, purpose: str, payload: str, seconds: float, mocked: bool) -> None:
        self.calls.append({
            "provider": provider,
            "purpose": purpose,
            "payload": payload,
            "seconds": seconds,
            "mocked": mocked,
        })

    @property
    def count(self) -> int:
        return len(self.calls)

    @property
    def seconds(self) -> float:
        return sum(c["seconds"] for c in self.calls)


def extract_json(text: str) -> dict:
    """모델 응답에서 첫 번째 JSON 객체를 꺼냅니다."""
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end == -1 or end < start:
        raise LLMError("JSON 객체를 찾지 못했습니다.")
    try:
        value = json.loads(text[start:end + 1])
    except json.JSONDecodeError as error:
        raise LLMError(f"JSON 파싱 실패: {error}") from error
    if not isinstance(value, dict):
        raise LLMError("최상위 값이 객체가 아닙니다.")
    return value


def _post(url: str, headers: dict, body: dict) -> dict:
    request = urllib.request.Request(
        url,
        data=json.dumps(body, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json", **headers},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            return json.loads(response.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as error:
        raise LLMError(f"API 호출 실패: {error}") from error


def _openai_json(config: Config, system: str, user: str, temperature: float) -> dict:
    data = _post(
        OPENAI_URL,
        {"Authorization": f"Bearer {config.openai_key}"},
        {
            "model": config.openai_model,
            "temperature": temperature,
            "response_format": {"type": "json_object"},
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
        },
    )
    try:
        text = data["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError) as error:
        raise LLMError(f"OpenAI 응답 형식이 맞지 않습니다: {error}") from error
    return extract_json(text)


def _claude_json(config: Config, system: str, user: str) -> dict:
    data = _post(
        ANTHROPIC_URL,
        {"x-api-key": config.anthropic_key, "anthropic-version": "2023-06-01"},
        {
            "model": config.anthropic_model,
            "max_tokens": 1500,
            "system": system,
            "messages": [{"role": "user", "content": user}],
        },
    )
    try:
        text = "".join(block.get("text", "") for block in data.get("content", []) if block.get("type") == "text")
    except (AttributeError, TypeError) as error:
        raise LLMError(f"Claude 응답 형식이 맞지 않습니다: {error}") from error
    return extract_json(text)


# ---------------------------------------------------------------------------
# 고정 응답(모의) 구현. 실제 키가 없을 때만 쓰며, 같은 입력 구조를 받습니다.
# ---------------------------------------------------------------------------

def _mock_classify(question: str) -> dict:
    topics = []
    if any(word in question for word in ("출장", "정산", "경비", "식대", "식비", "교통비", "숙박", "영수증", "일당")):
        topics.append("A")
    if any(word in question for word in ("연봉", "급여", "팀별")):
        topics.append("B")
    if any(word in question for word in ("연차", "휴가")):
        topics.append("C")
    return {"topics": topics}


def _mock_draft(evidence: list[tuple[str, str, str]], feedback: dict | None) -> dict:
    """고정 초안. 수정 요청이 없을 때 A 주제 초안에만 잘못된 출처 ID(A-9)를 넣어
    평가 실패 -> 수정 -> 통과 경로를 보여 줍니다."""
    items = []
    for topic in dict.fromkeys(t for _, t, _ in evidence):
        rows = [(cid, body) for cid, t, body in evidence if t == topic]
        sources = [cid for cid, _ in rows]
        if feedback is None and topic == "A":
            sources = ["A-9"]
        answer = " ".join(body for _, body in rows)
        items.append({"topic": topic, "answer": answer, "source_ids": sources})
    return {"items": items}


def _mock_evaluate(evidence: list[tuple[str, str, str]], draft_items: list[dict]) -> dict:
    valid_ids = {cid for cid, _, _ in evidence}
    evaluations = []
    for item in draft_items:
        sources = item.get("source_ids") or []
        sources_ok = bool(sources) and all(s in valid_ids for s in sources)
        answered = bool(str(item.get("answer", "")).strip())
        evaluations.append({
            "topic": item.get("topic"),
            "answered": answered,
            "grounded": sources_ok,
            "sources_ok": sources_ok,
            "feedback": "" if sources_ok else "출처 ID가 허용된 근거에 없습니다.",
        })
    return {"evaluations": evaluations}


# ---------------------------------------------------------------------------
# 단계별 공개 함수
# ---------------------------------------------------------------------------

CLASSIFY_SYSTEM = (
    "사용자 질문이 아래 유형 중 어디에 해당하는지 고르세요. "
    + " ".join(f"{k}: {v}." for k, v in TOPIC_LABELS.items())
    + " 해당하는 것이 없으면 빈 목록입니다. 반드시 JSON만 출력하세요. "
    + '형식: {"topics": ["A", "B"]}'
)


def classify_once(config: Config, question: str, trace: Trace, temperature: float = 0.7) -> dict:
    user = f"질문: {question}"
    payload = CLASSIFY_SYSTEM + "\n" + user
    started = time.perf_counter()
    if config.openai_key:
        result = _openai_json(config, CLASSIFY_SYSTEM, user, temperature)
    else:
        result = _mock_classify(question)
    trace.add("openai", "classify", payload, time.perf_counter() - started, not config.openai_key)
    return result


DRAFT_SYSTEM = (
    "너는 사내 안내 챗봇이다. 아래 '근거' 안의 내용만 사용해 항목별로 답하라. "
    "근거에 없는 내용은 쓰지 말고, 각 항목의 source_ids 에는 사용한 근거 ID만 넣어라. "
    "반드시 JSON만 출력하라. "
    '형식: {"items": [{"topic": "A", "answer": "...", "source_ids": ["A-1"]}]}'
)


def _evidence_text(evidence: list[tuple[str, str, str]]) -> str:
    return "\n".join(f"[{cid}] ({DOCS[topic]['title']}) {body}" for cid, topic, body in evidence)


def draft_answers(config: Config, question: str, evidence: list, trace: Trace,
                  feedback: dict | None = None) -> dict:
    user = f"질문: {question}\n\n근거:\n{_evidence_text(evidence)}"
    if feedback:
        user += "\n\n수정 요청(이 항목들만 다시 쓰세요):\n" + json.dumps(feedback, ensure_ascii=False)
    payload = DRAFT_SYSTEM + "\n" + user
    purpose = "draft_repair" if feedback else "draft"
    started = time.perf_counter()
    if config.openai_key:
        result = _openai_json(config, DRAFT_SYSTEM, user, 0.0)
    else:
        result = _mock_draft(evidence, feedback)
    trace.add("openai", purpose, payload, time.perf_counter() - started, not config.openai_key)
    return result


EVAL_SYSTEM = (
    "너는 답변 검수자다. 질문, 근거, 초안 답변을 보고 항목마다 판정하라. "
    "answered: 질문에 답했는가. grounded: 내용이 근거와 일치하는가. "
    "sources_ok: source_ids 가 실제 사용한 근거인가. "
    "문제가 있으면 feedback 에 수정 의견을 쓰라. 반드시 JSON만 출력하라. "
    '형식: {"evaluations": [{"topic": "A", "answered": true, "grounded": true, '
    '"sources_ok": true, "feedback": ""}]}'
)


def evaluate_answers(config: Config, question: str, evidence: list, draft_items: list[dict],
                     trace: Trace, purpose: str = "evaluate") -> dict:
    user = (
        f"질문: {question}\n\n근거:\n{_evidence_text(evidence)}\n\n"
        f"초안:\n{json.dumps(draft_items, ensure_ascii=False)}"
    )
    payload = EVAL_SYSTEM + "\n" + user
    started = time.perf_counter()
    if config.anthropic_key:
        result = _claude_json(config, EVAL_SYSTEM, user)
    else:
        result = _mock_evaluate(evidence, draft_items)
    trace.add("claude", purpose, payload, time.perf_counter() - started, not config.anthropic_key)
    return result
