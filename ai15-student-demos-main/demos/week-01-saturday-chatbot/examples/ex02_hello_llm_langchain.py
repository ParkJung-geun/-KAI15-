"""ex01과 같은 질문을 LangChain으로 보냅니다. 두 파일을 나란히 보면 차이가 보입니다.
"""
import os

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI

# 실습 폴더의 .env 파일에서 OPENAI_API_KEY를 읽어 옵니다.
# 키를 코드에 직접 적을 수도 있지만(ChatOpenAI(api_key="sk-...")), 화면 공유나 GitHub에서 키가 드러나므로 .env를 씁니다.
load_dotenv()
if not os.getenv("OPENAI_API_KEY"):
    print(".env 파일의 OPENAI_API_KEY= 뒤에 내 OpenAI 키를 붙여넣고 다시 실행하세요.")
    raise SystemExit

model = ChatOpenAI(model="gpt-4.1-mini")  # 키는 OPENAI_API_KEY에서 자동으로 가져옵니다.
# Claude로 바꾸려면 이 한 줄만 ChatAnthropic(model="claude-haiku-4-5", max_tokens=200)으로 바꾸면 됩니다.
# 아래 invoke()와 .text는 그대로 둡니다. SDK로 직접 부를 때는 ex01처럼 회사마다 호출 코드를 새로 써야 합니다.
response = model.invoke([
    SystemMessage(content="초보자도 이해할 수 있도록 한국어로 한 문장만 답해 줘."),
    HumanMessage(content="Python 가상환경이 뭐예요?"),
])
# 이 글자가 웹 화면(프론트)에서는 채팅 말풍선으로 보일 뿐입니다.
print(response.text)
