"""8-1. LangChain으로 OpenAI 모델에 옵션을 넣어 호출하는 가장 단순한 예제입니다.

ex08_langchain_options.py가 어렵다면 이 파일부터 보세요. 옵션 값을 코드에 직접 적어 두었습니다.
실행: python -m examples.ex08_1_openai_options
"""
import os

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI

# 1) .env 파일에서 OPENAI_API_KEY를 읽어 옵니다.
load_dotenv()
if not os.getenv("OPENAI_API_KEY"):
    print(".env 파일의 OPENAI_API_KEY= 뒤에 내 OpenAI 키를 붙여넣고 다시 실행하세요.")
    raise SystemExit

# 2) 모델과 옵션을 정합니다. 숫자를 바꿔 가며 답이 어떻게 달라지는지 보세요.
model = ChatOpenAI(
    model="gpt-4.1-mini",  # 사용할 모델 이름
    temperature=0.2,       # 0에 가까울수록 매번 비슷한 답, 높을수록(최대 2) 다양한 답
    top_p=0.9,             # 점수 높은 후보부터 합쳐 90%까지만 후보로 씁니다 (보통 temperature와 둘 중 하나만 바꿉니다)
    max_tokens=200,        # 답변 길이(토큰) 상한. 너무 작으면 답이 중간에 끊깁니다
)
# 참고: GPT-6.2 같은 추론 모델은 temperature·top_p 대신 reasoning={"effort": "low"} 로 생각하는 양을 조절합니다.

# 3) 보낼 메시지를 만듭니다. 시스템 프롬프트 = 답하는 규칙, 유저 프롬프트 = 질문
messages = [
    SystemMessage(content="초보자도 이해할 수 있도록 한국어로 두 문장만 답해 줘."),
    HumanMessage(content="temperature를 낮추면 무엇이 달라져?"),
]

# 4) 모델을 호출하고 답을 콘솔에 출력합니다. 웹 화면에서는 이 글자가 말풍선으로 보일 뿐입니다.
response = model.invoke(messages)
print(response.text)
