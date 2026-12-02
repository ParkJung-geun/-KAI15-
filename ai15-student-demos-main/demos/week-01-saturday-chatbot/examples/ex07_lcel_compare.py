"""LCEL(`|`)을 쓴 코드와 쓰지 않은 코드를 같은 입력으로 실행해 결과를 비교합니다."""
from langchain_core.messages import AIMessage
from langchain_core.runnables import RunnableLambda

from .ex06_langchain_pipeline import answer as answer_with_lcel
from .ex05_langchain_steps import answer as answer_with_steps


# 장표에 옮겨 쓸 핵심 코드입니다. 실제 코드는 각 파일의 answer() 함수에 있습니다.
LCEL_CODE = """\
chain = prompt | model
message = chain.invoke(inputs)
return message.text"""

STEPS_CODE = """\
messages = prompt.invoke(inputs)
message = model.invoke(messages)
return message.text"""


if __name__ == '__main__':
    # 모델이 받은 메시지를 그대로 보여 주는 예제 모델입니다. API 키가 필요 없습니다.
    def show_messages(value):
        lines = [f'{message.type} · {message.content}' for message in value.to_messages()]
        return AIMessage(content='\n'.join(lines))

    example_model = RunnableLambda(show_messages)
    # 두 방식에 같은 입력을 넣고 결과를 비교합니다.
    arguments = (example_model, '쉬운 한국어로 두 문장만 써 줘.', '가상환경은 왜 만드나요?')
    result_with_lcel = answer_with_lcel(*arguments)
    result_with_steps = answer_with_steps(*arguments)

    print('[LCEL 사용: ex06_langchain_pipeline]')
    print(LCEL_CODE)
    print('\n[LCEL 없이 한 단계씩: ex05_langchain_steps]')
    print(STEPS_CODE)
    print('\n[같은 입력의 결과]')
    print(result_with_steps)
    print(f'\n두 방식의 결과가 같은가요? {result_with_lcel == result_with_steps}')
