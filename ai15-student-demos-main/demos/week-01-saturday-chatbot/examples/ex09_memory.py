"""모델에 함께 보낼 이전 대화를 고르는 예제입니다. API 키 없이 실행됩니다."""


def history_for(turns, route):
    """같은 유형의 최근 질문·답변 3쌍을 오래된 순으로 가져옵니다."""
    recent = [turn for turn in turns if turn['route'] == route][-3:]
    messages = []
    for turn in recent:
        messages.append(('human', turn['question']))
        messages.append(('ai', turn['answer']))
    return messages


if __name__ == '__main__':
    # 예시 대화에서 일상 대화만 골라 봅니다.
    turns = [
        {'route': 'daily', 'question': '점심은 김밥을 먹었어.', 'answer': '김밥으로 기록했어요.'},
        {'route': 'coding', 'question': '함수가 뭐야?', 'answer': '다시 쓸 수 있게 묶어 둔 코드예요.'},
        {'route': 'daily', 'question': '저녁은 뭐 먹을까?', 'answer': '채소를 곁들인 메뉴를 골라보세요.'},
    ]
    print(history_for(turns, 'daily'))
