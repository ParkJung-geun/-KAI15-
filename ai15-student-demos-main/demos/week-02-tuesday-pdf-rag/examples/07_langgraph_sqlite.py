from importlib import import_module
from typing import TypedDict

from langgraph.graph import END, START, StateGraph

if not __package__:
    import _paths  # 직접 실행할 때도 같은 실습 폴더에서 03번을 찾습니다.

# 숫자로 시작하는 파일명은 문자열로 넘겨 불러옵니다.
sqlite_search = import_module("examples.03_search")


class State(TypedDict, total=False):
    question: str
    source: str
    pages: str
    answer: str


def search(state):
    # 02번이 만든 SQLite에서 03번 검색 함수로 가장 가까운 청크를 가져옵니다.
    matches = sqlite_search.search(state["question"], k=1)
    if not matches or matches[0][3] > sqlite_search.MAX_DISTANCE:
        return {"source": ""}

    _, text, pages, _ = matches[0]
    return {"source": text.split(" - ", 1)[-1], "pages": pages}


def draft(state):
    # 찾은 원문의 배출 요령을 답변으로 씁니다.
    return {"answer": state["source"]}


def check(state):
    # 이 예제의 PDF로는 특정 아파트의 수거함 위치를 답할 수 없습니다.
    if not state["answer"] or "아파트" in state["question"]:
        return "hold"
    return "done"


def hold(state):
    return {"answer": "자료에 없어요.", "pages": ""}


graph = StateGraph(State)
graph.add_node("search", search)
graph.add_node("draft", draft)
graph.add_node("hold", hold)
graph.add_edge(START, "search")
graph.add_edge("search", "draft")
graph.add_conditional_edges("draft", check, {"done": END, "hold": "hold"})
graph.add_edge("hold", END)
app = graph.compile()

if __name__ == "__main__":
    for question in (sqlite_search.QUESTION, "우리 아파트 식용유 수거함은 몇 동 앞에 있어요?"):
        result = app.invoke({"question": question})
        print(question)
        print(result["answer"])
        if result.get("pages"):
            print(f"출처: recycling.pdf {result['pages']}쪽")
