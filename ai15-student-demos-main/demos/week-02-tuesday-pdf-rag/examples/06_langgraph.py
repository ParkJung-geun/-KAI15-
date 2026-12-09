from typing import TypedDict

from langgraph.graph import END, START, StateGraph


class State(TypedDict, total=False):
    question: str
    source: str
    answer: str


def search(state):
    # 문서 한 줄에서 키워드만 확인합니다. PDF 8쪽의 일반 배출 요령입니다.
    rule = "지자체나 재활용사업자가 마련한 수거장소 또는 전용수거함에 배출합니다."
    return {"source": rule if "식용유" in state["question"] else ""}


def draft(state):
    # 오늘은 분기를 보는 실습입니다. 찾은 문장을 그대로 초안으로 씁니다.
    return {"answer": state["source"]}


def check(state):
    # 일반 배출 요령으로는 특정 아파트의 수거함 위치에 답할 수 없습니다.
    if not state["answer"] or "아파트" in state["question"]:
        return "hold"
    return "done"


def hold(state):
    return {"answer": "자료에 없어요."}


graph = StateGraph(State)
graph.add_node("search", search)
graph.add_node("draft", draft)
graph.add_node("hold", hold)
graph.add_edge(START, "search")
graph.add_edge("search", "draft")
graph.add_conditional_edges("draft", check, {"done": END, "hold": "hold"})
graph.add_edge("hold", END)

app = graph.compile()
for question in (
    "튀김하고 남은 식용유는 어디에 버려요?",
    "우리 아파트 식용유 수거함은 몇 동 앞에 있어요?",
):
    print(question)
    print(app.invoke({"question": question})["answer"])
