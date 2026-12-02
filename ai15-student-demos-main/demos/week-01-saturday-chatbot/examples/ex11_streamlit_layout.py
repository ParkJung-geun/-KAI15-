"""LLM 없이 Streamlit 화면 배치만 보여 주는 예제입니다.

교안의 화면 용어(헤더, 사이드바, 섹션, 패널, 카드, 탭, 버튼, 입력창, 모달, 토스트, 푸터)가
코드에서 어떤 함수인지 확인합니다. 실행: python -m streamlit run examples/ex11_streamlit_layout.py
"""
import streamlit as st

# 브라우저 탭 제목과 넓은 화면 배치를 정합니다. 오른쪽 위 ⋮ 메뉴(햄버거 메뉴)는 Streamlit이 자동으로 넣습니다.
st.set_page_config(page_title="화면 배치 연습", layout="wide")

# 헤더: 화면 맨 위 제목과 한 줄 설명입니다.
st.title("헤더 · 화면 배치 연습")
st.caption("LLM 호출 없이 화면 구성 요소만 배치했습니다.")

# 사이드바: 왼쪽에 접히는 영역입니다. 설정이나 메뉴를 둡니다.
with st.sidebar:
    st.header("사이드바")
    mode = st.radio("모드", ["일상", "코딩", "자유"])
    st.toggle("최근 대화 기억", value=True)

# 섹션: 제목으로 나눈 본문 영역입니다.
st.subheader("섹션 · 오늘의 요약")

# 패널과 카드: 화면을 칸(columns)으로 나누고, 테두리 있는 상자(container)를 카드처럼 씁니다.
left, right = st.columns(2)
with left:
    with st.container(border=True):
        st.markdown("**카드 1 · 선택한 모드**")
        st.write(f"지금 모드는 '{mode}'입니다.")
with right:
    with st.container(border=True):
        st.markdown("**카드 2 · 오늘 질문 수**")
        st.metric("질문", 3, delta=1)

# 탭: 같은 자리에서 내용을 바꿔 보여 줍니다.
tab_chat, tab_ab = st.tabs(["채팅", "프롬프트 A/B"])
with tab_chat:
    # 말풍선: 대화 한 줄씩 보여 줍니다. 실제 앱은 여기에 LLM 답변을 넣습니다.
    with st.chat_message("user"):
        st.write("점심 메뉴 추천해 줘.")
    with st.chat_message("assistant"):
        st.write("(여기에 LLM 답변이 들어갑니다.)")
with tab_ab:
    st.text_area("시스템 프롬프트 A", "짧게 답해 줘.")
    st.text_area("시스템 프롬프트 B", "예시를 하나 들어 자세히 답해 줘.")


# 모달(팝업): 화면 위에 잠깐 뜨는 창입니다.
@st.dialog("모달 · 도움말")
def show_help():
    st.write("사이드바에서 모드를 고르고 아래 입력창에 질문을 쓰세요.")


# 버튼: 누르면 모달이나 토스트(잠깐 떴다 사라지는 알림)를 띄웁니다.
col_a, col_b = st.columns(2)
if col_a.button("모달 열기"):
    show_help()
if col_b.button("토스트 띄우기"):
    st.toast("저장했어요!")

# 푸터: 본문 맨 아래 작은 안내입니다.
st.divider()
st.caption("푸터 · AI 심화캠프 15기 실습")

# 입력창: 화면 맨 아래에 고정되는 채팅 입력창입니다.
question = st.chat_input("질문을 입력하세요")
if question:
    st.toast(f"입력한 질문: {question}")
