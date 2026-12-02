"""`|` 없이 템플릿, 모델, 답 순서로 한 단계씩 호출하는 예제입니다. API 키 없이 실행됩니다."""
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
    # 1단계: 템플릿 빈칸에 지시, 이전 대화, 질문을 채워 모델에 보낼 메시지를 만듭니다.
    messages = prompt.invoke({'system_prompt': system_prompt, 'question': question, 'history': history or []})
    # 2단계: 만든 메시지를 모델에 보내고 답변 메시지를 받습니다.
    message = model.invoke(messages)
    # 3단계: 답변 메시지에서 글자만 꺼냅니다.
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
