"""LCEL(`|`)로 템플릿과 모델을 이어 답을 받는 예제입니다. API 키 없이 실행됩니다."""

# answer()의 model 자리에 ChatOpenAI를 넣든 ChatAnthropic을 넣든 똑같이 동작합니다.
# 토요일 챗봇(app.py)이 일상(OpenAI)과 코딩(Claude)을 이 함수 하나로 부르는 이유입니다.
from langchain_core.messages import AIMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.runnables import RunnableLambda


# 시스템 지시, 이전 대화, 질문이 들어갈 자리를 만든 템플릿입니다.
prompt = ChatPromptTemplate.from_messages([
    ('system', '{system_prompt}'),
    MessagesPlaceholder('history'),
    ('human', '{question}'),
])


def answer(model, system_prompt, question, history=None):
    # 템플릿과 모델을 `|`로 이어 한 번에 호출하고 답 글자를 돌려줍니다.
    chain = prompt | model
    message = chain.invoke({'system_prompt': system_prompt, 'question': question, 'history': history or []})
    return message.text


def compare_prompts(model, question, prompt_a, prompt_b):
    # 같은 질문에 시스템 프롬프트 두 개로 각각 답을 받습니다.
    return answer(model, prompt_a, question), answer(model, prompt_b, question)


if __name__ == '__main__':
    # 모델이 받은 메시지를 그대로 보여 주는 예제 모델로 실행합니다.
    def show_messages(value):
        lines = [f'{message.type} · {message.content}' for message in value.to_messages()]
        return AIMessage(content='\n'.join(lines))

    example_model = RunnableLambda(show_messages)
    print(answer(example_model, '쉬운 한국어로 두 문장만 써 줘.', '가상환경은 왜 만드나요?'))
