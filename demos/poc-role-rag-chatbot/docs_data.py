"""가상 문서 3개와 역할별 열람 권한.

week-03-chatbot-design/04_role_filter.py 의 DOCS(allowed_roles) 구조를 가져와
A/B/C 문서와 게스트 역할을 추가했습니다. 모든 내용은 실습용 가상 문서입니다.
"""

ROLES = {
    "employee": "일반 직원",
    "hr": "인사팀",
    "guest": "게스트",
}

# 주제 코드 -> 문서. allowed_roles 에 없는 역할은 본문과 출처를 받을 수 없습니다.
DOCS = {
    "A": {
        "title": "출장비 안내",
        "allowed_roles": ["employee", "hr"],
        "chunks": [
            ("A-1", "출장비는 출장 전 신청서를 올리고 귀가 후 7일 이내에 정산합니다."),
            ("A-2", "교통비와 숙박비는 영수증이 있어야 하며, 식비는 출장 일당 기준으로 지급합니다."),
        ],
    },
    "B": {
        "title": "팀별 연봉표",
        "allowed_roles": ["hr"],
        "chunks": [
            ("B-1", "(가상) 개발1팀 연봉 기준표: 팀원 A 5,200만 원, 팀원 B 4,800만 원."),
            ("B-2", "(가상) 마케팅팀 연봉 기준표: 팀원 C 4,600만 원, 팀장 D 6,100만 원."),
        ],
    },
    "C": {
        "title": "연차 규정",
        "allowed_roles": ["employee", "hr"],
        "chunks": [
            ("C-1", "연차는 입사 후 1년간 매월 1일씩 발생하며, 1년 이상 근속 시 15일이 발생합니다."),
            ("C-2", "연차 사용은 사용 3일 전까지 팀장에게 신청하고 승인을 받아야 합니다."),
        ],
    },
}

TOPIC_LABELS = {
    # 분류 프롬프트에는 문서 제목이나 본문 대신 질문 유형만 보냅니다.
    "A": "출장 경비 정산 관련 질문",
    "B": "팀별 급여 관련 질문",
    "C": "연차와 휴가 관련 질문",
}


def can_read(role: str, topic: str) -> bool:
    return role in DOCS[topic]["allowed_roles"]


def split_by_permission(role: str, topics: list[str]) -> tuple[list[str], list[str]]:
    """주제 목록을 (허용, 거부) 두 묶음으로 나눕니다. 서버에서만 호출합니다."""
    allowed = [t for t in topics if can_read(role, t)]
    denied = [t for t in topics if not can_read(role, t)]
    return allowed, denied


def allowed_chunks(role: str, topics: list[str]) -> list[tuple[str, str, str]]:
    """허용된 주제의 (청크 ID, 주제, 본문)만 돌려줍니다."""
    rows = []
    for topic in topics:
        if can_read(role, topic):
            for chunk_id, body in DOCS[topic]["chunks"]:
                rows.append((chunk_id, topic, body))
    return rows
