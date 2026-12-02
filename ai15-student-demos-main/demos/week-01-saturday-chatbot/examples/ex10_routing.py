"""질문을 일상 경로와 코딩 경로로 나누는 LangGraph 예제입니다. API 키 없이 실행됩니다."""
from typing import Literal, NotRequired, TypedDict

from langgraph.graph import END, START, StateGraph

from .ex09_memory import history_for


# 경로(daily, coding)와 질문 방식(daily, coding, auto)의 이름표입니다.
Route = Literal['daily', 'coding']
Mode = Literal['daily', 'coding', 'auto']


# 단계마다 주고받는 값(질문, 대화 기록, 경로, 답변)입니다.
class ChatState(TypedDict):
    mode: Mode
    question: str
    turns: list[dict[str, str]]
    route: NotRequired[Route]
    answer: NotRequired[str]


def build_graph(classifier, daily_answer, coding_answer):
    # 분류, 일상 답변, 코딩 답변 세 단계를 이어 질문이 지나갈 경로를 만듭니다.
    def classify(state: ChatState):
        previous = state['turns'][-1] if state['turns'] else None
        return {'route': classifier(state['question'], previous)}

    def daily(state: ChatState):
        history = history_for(state['turns'], 'daily')
        return {'route': 'daily', 'answer': daily_answer(state['question'], history)}

    def coding(state: ChatState):
        history = history_for(state['turns'], 'coding')
        return {'route': 'coding', 'answer': coding_answer(state['question'], history)}

    # 단계(노드)를 등록하고 단계 사이의 길을 이어 줍니다.
    graph = StateGraph(ChatState)
    graph.add_node('classify', classify)
    graph.add_node('daily', daily)
    graph.add_node('coding', coding)
    graph.add_conditional_edges(START, lambda state: state['mode'], {
        'auto': 'classify', 'daily': 'daily', 'coding': 'coding',
    })
    graph.add_conditional_edges('classify', lambda state: state['route'], {'daily': 'daily', 'coding': 'coding'})
    graph.add_edge('daily', END)
    graph.add_edge('coding', END)
    return graph.compile()


def sample_classify(question, previous):
    # 키 없이 쓰는 분류 규칙입니다. 코딩 낱말이 있으면 coding으로 봅니다.
    coding_words = ('코딩', '코드', '파이썬', '자바스크립트', '버그', '함수', 'python', 'fetch', 'api', 'sql')
    if any(word in question.lower() for word in coding_words):
        return 'coding'
    if previous and question.startswith(('그거', '그건', '더 자세히', '예시를 더')):
        return previous['route']
    return 'daily'


if __name__ == '__main__':
    # 세 가지 질문 방식이 어느 경로를 타는지 출력합니다.
    graph = build_graph(sample_classify, lambda question, history: 'OpenAI 경로', lambda question, history: 'Claude 경로')
    for mode, question in [('daily', '오늘 저녁 추천해 줘.'), ('coding', 'fetch 사용법'), ('auto', '파이썬 함수 예시 보여줘.')]:
        result = graph.invoke({'mode': mode, 'question': question, 'turns': []})
        print(f'{mode} → {result["route"]} · {result["answer"]}')
