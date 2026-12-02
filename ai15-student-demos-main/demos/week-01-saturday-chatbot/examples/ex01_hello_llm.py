"""가장 단순한 LLM 호출입니다. 질문 하나를 OpenAI에 보내고 답을 콘솔에 출력합니다."""
import os

from dotenv import load_dotenv
from openai import OpenAI

# 실습 폴더의 .env 파일에서 OPENAI_API_KEY를 읽어 옵니다.
# 키를 코드에 직접 적을 수도 있지만(OpenAI(api_key="sk-...")), 화면 공유나 GitHub에서 키가 드러나므로 .env를 씁니다.
load_dotenv()
if not os.getenv("OPENAI_API_KEY"):
    print(".env 파일의 OPENAI_API_KEY= 뒤에 내 OpenAI 키를 붙여넣고 다시 실행하세요.")
    raise SystemExit

client = OpenAI()  # 키는 OPENAI_API_KEY에서 자동으로 가져옵니다.
response = client.responses.create(
    model="gpt-4.1-mini",
    instructions="초보자도 이해할 수 있도록 한국어로 한 문장만 답해 줘.",
    input="Python 가상환경이 뭐예요?",
    max_output_tokens=16,  # 답변 길이(토큰) 상한입니다. 너무 짧으면 답이 중간에 끊깁니다.
)
# 이 글자가 웹 화면(프론트)에서는 채팅 말풍선으로 보일 뿐입니다.
print(response.output_text)
