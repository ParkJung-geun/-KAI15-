"""8-2. LangChain으로 Claude 모델에 옵션을 넣어 호출하는 가장 단순한 예제입니다.

8-1(OpenAI)과 나란히 보면 회사만 바뀌고 코드 모양은 거의 같다는 것을 알 수 있습니다.
실행: python -m examples.ex08_2_claude_options
"""
import os

from dotenv import load_dotenv
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, SystemMessage

# 1) .env 파일에서 ANTHROPIC_API_KEY를 읽어 옵니다.
load_dotenv()
if not os.getenv("ANTHROPIC_API_KEY"):
    print(".env 파일의 ANTHROPIC_API_KEY= 뒤에 내 Anthropic 키를 붙여넣고 다시 실행하세요.")
    raise SystemExit

# 2) 모델과 옵션을 정합니다. 숫자를 바꿔 가며 답이 어떻게 달라지는지 보세요.
model = ChatAnthropic(
    model="claude-haiku-4-5",  # 사용할 모델 이름 (토요일 챗봇의 코딩 모드와 같은 모델)
    temperature=0.2,           # 0에 가까울수록 매번 비슷한 답, 높을수록(최대 1) 다양한 답
    top_k=40,                  # 점수 높은 후보 40개 안에서만 고릅니다 (OpenAI에는 없는 옵션)
    max_tokens=200,            # 답변 길이(토큰) 상한. Claude는 이 값을 꼭 정해야 합니다
)
# 참고: 최신 Claude 모델은 temperature·top_k 대신 effort(생각하는 양)로 조절하는 쪽으로 바뀌고 있습니다.

# 3) 보낼 메시지를 만듭니다. 시스템 프롬프트 = 답하는 규칙, 유저 프롬프트 = 질문
messages = [
    SystemMessage(content="초보자도 이해할 수 있도록 한국어로 두 문장만 답해 줘."),
    HumanMessage(content="top_k를 작게 하면 무엇이 달라져?"),
]

# 4) 모델을 호출하고 답을 콘솔에 출력합니다. 웹 화면에서는 이 글자가 말풍선으로 보일 뿐입니다.
response = model.invoke(messages)
print(response.text)
