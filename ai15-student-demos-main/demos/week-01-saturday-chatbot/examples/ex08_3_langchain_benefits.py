"""8-3. RAG 없이도 보이는 LangChain의 이점 세 가지를 차례로 실행합니다.

① 회사를 바꿔도 호출 코드가 같다  ② 한 회사가 실패하면 다른 회사로 자동 전환(fallback)
③ 답을 문자열이 아니라 파이썬 객체로 받는다(구조화 출력)
실행: python -m examples.ex08_3_langchain_benefits
"""
import os
from typing import Literal

from dotenv import load_dotenv
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI
from pydantic import BaseModel

load_dotenv()  # .env 에서 OPENAI_API_KEY, ANTHROPIC_API_KEY 를 읽어 옵니다.
if not os.getenv("ANTHROPIC_API_KEY"):
    print(".env 파일의 ANTHROPIC_API_KEY= 뒤에 내 Anthropic 키를 붙여넣고 다시 실행하세요.")
    raise SystemExit

# 두 회사 모델을 준비합니다. 키가 없거나 틀려도 만들 때는 오류가 나지 않고, 호출할 때 오류가 납니다.
openai_model = ChatOpenAI(model="gpt-4.1-mini", max_tokens=150, api_key=os.getenv("OPENAI_API_KEY") or "키-없음")
claude_model = ChatAnthropic(model="claude-haiku-4-5", max_tokens=150)

messages = [
    SystemMessage(content="한국어로 한 문장만 답해 줘."),
    HumanMessage(content="점심 메뉴 하나만 추천해 줘."),
]

print("① 회사를 바꿔도 호출 코드가 같다")
# SDK로 직접 부르면 OpenAI는 client.responses.create(instructions=..., input=...),
# Claude는 client.messages.create(system=..., messages=..., max_tokens=...) 처럼 인자 이름과 답 꺼내는 법이 다릅니다.
# LangChain에서는 모델 객체만 바꾸고 invoke(messages)와 .text 는 그대로 씁니다.
for name, model in [("OpenAI", openai_model), ("Claude", claude_model)]:
    try:
        print(f"  {name}: {model.invoke(messages).text}")
    except Exception as error:  # 키가 틀리면 여기로 옵니다. 실제 서비스라면 사용자는 빈 화면을 보게 됩니다.
        print(f"  {name}: 호출 실패 ({type(error).__name__}) → 이럴 때 ②가 필요합니다.")

print("\n② 한 회사가 실패하면 다른 회사로 자동 전환 (with_fallbacks)")
# OpenAI를 먼저 부르고, 실패하면 Claude가 대신 답합니다. 코드 한 줄로 '장애 대비'가 됩니다.
safe_model = openai_model.with_fallbacks([claude_model])
answer = safe_model.invoke(messages)
print(f"  답: {answer.text}")
print(f"  실제로 답한 모델: {answer.response_metadata.get('model_name') or answer.response_metadata.get('model')}")


print("\n③ 답을 파이썬 객체로 받는다 (with_structured_output)")


# 받고 싶은 답의 모양을 클래스로 정합니다. 모델은 이 모양에 맞춰 답합니다.
class Meal(BaseModel):
    menu: str  # 음식 이름
    meal_time: Literal["아침", "점심", "저녁", "간식"]  # 정해진 값 중 하나
    is_healthy: bool  # 건강한 식사인지 참/거짓


structured = claude_model.with_structured_output(Meal)
meal = structured.invoke("오늘 점심에 김밥이랑 라면 먹었어.")
# 문자열을 잘라 낼 필요 없이 점(.)으로 바로 꺼내 씁니다. 화면에 표나 그래프로 그리기 쉬워집니다.
print(f"  메뉴: {meal.menu} / 시간: {meal.meal_time} / 건강한 식사: {meal.is_healthy}")
