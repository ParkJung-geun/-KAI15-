"""LangChain으로 OpenAI·Claude 모델을 만들 때 쓰는 옵션과, 그 설정이 API 요청의 어떤 값이 되는지 보여 주는 예제입니다.
API 키 없이 실행됩니다. 모델 객체만 만들고 호출하지 않으므로 실제 요청은 나가지 않습니다."""
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI


# 가짜 키입니다. invoke()를 부르지 않으므로 이 키로 요청이 나가지 않습니다.
FAKE_KEY = 'sk-example-not-a-real-key'

# 시스템 프롬프트와 유저 프롬프트는 모델 옵션이 아니라 메시지 목록으로 넣습니다.
# 대화 기록을 함께 보내려면 이 목록 가운데에 이전 질문과 답을 끼워 넣으면 됩니다.
MESSAGES = [
    SystemMessage(content='초보자에게 두 문장으로 설명해 주세요.'),
    HumanMessage(content='temperature가 뭐예요?'),
]

# LangChain 인자 이름 → API 요청에 들어가는 이름입니다. (공식 문서와 설치된 패키지로 2026-12-01 확인)
# OpenAI는 Responses API(use_responses_api=True) 기준입니다. max_tokens는 max_output_tokens가 됩니다.
OPENAI_FIELDS = {
    'model_name': 'model',
    'temperature': 'temperature',
    'top_p': 'top_p',
    'max_tokens': 'max_output_tokens',
    'reasoning': 'reasoning',
}
# Claude는 Messages API 기준입니다. effort로 넣은 값은 output_config.effort가 됩니다.
CLAUDE_FIELDS = {
    'model': 'model',
    'temperature': 'temperature',
    'top_p': 'top_p',
    'top_k': 'top_k',
    'max_tokens': 'max_tokens',
    'reasoning_effort': 'output_config.effort',
    'thinking': 'thinking',
}


def option_examples():
    """모델별 설정 예시 네 개를 (제목, 모델 객체, 주의할 점) 목록으로 돌려줍니다."""
    # timeout(초)과 max_retries(재시도 횟수)는 요청 본문이 아니라 연결 설정입니다. app.py와 같은 값을 씁니다.
    connection = {'api_key': FAKE_KEY, 'timeout': 20, 'max_retries': 0}
    return [
        (
            'OpenAI · GPT-4.1 mini (추론 단계가 없는 모델)',
            ChatOpenAI(model='gpt-4.1-mini', use_responses_api=True,
                       temperature=0.2, top_p=0.9, max_tokens=300, **connection),
            [
                'temperature는 0~2, top_p는 0~1이고 기본값은 둘 다 1입니다.',
                '공식 문서는 temperature와 top_p 중 하나만 바꾸라고 권합니다. 이 예제는 비교를 위해 둘 다 넣었습니다.',
                'OpenAI API에는 top_k 옵션이 없습니다.',
            ],
        ),
        (
            'OpenAI · GPT-6.2 Astra (추론 모델)',
            ChatOpenAI(model='gpt-6.2-astra', use_responses_api=True,
                       reasoning={'effort': 'low'}, max_tokens=2000, **connection),
            [
                '추론 강도는 reasoning={"effort": ...}로 정합니다. 기본값은 medium이고, 이 모델은 none을 받지 않습니다.',
                'GPT-6.2 모델에는 temperature와 top_p를 보내지 않습니다. LangChain은 넣으면 그대로 보내므로 직접 빼야 합니다.',
                'max_output_tokens에는 답변과 추론 토큰이 함께 들어가므로 넉넉히 잡습니다.',
            ],
        ),
        (
            'Claude · Haiku 4.5 (토요일 챗봇의 코딩 모델)',
            ChatAnthropic(model='claude-haiku-4-5', temperature=0.2, top_k=40, max_tokens=300, **connection),
            [
                'Claude API에는 top_k가 있습니다. 확장 사고를 켜지 않을 때 temperature·top_k를 씁니다.',
                'Haiku 4.5는 effort를 지원하지 않습니다. 대신 thinking={"type": "enabled", "budget_tokens": 1024}로 확장 사고를 켭니다.',
                'budget_tokens는 1024 이상이고 max_tokens보다 작아야 합니다. 그래서 확장 사고를 쓰면 max_tokens를 더 크게 잡습니다.',
                '확장 사고를 켜면 temperature·top_k는 함께 쓸 수 없고 top_p는 0.95~1만 됩니다.',
            ],
        ),
        (
            'Claude · Haiku 5.5 (effort 지원 모델)',
            ChatAnthropic(model='claude-haiku-5-5', effort='low', max_tokens=2000, **connection),
            [
                '추론 강도는 effort로 정합니다. 요청에는 output_config.effort로 들어가고 Haiku 5.5의 기본값은 medium입니다.',
                'Haiku 5.5에 temperature·top_p·top_k를 기본값이 아닌 값으로 보내면 400 오류가 납니다.',
                'API 버전 2026-10-21부터는 모든 모델에서 세 옵션을 보내면 400 오류가 납니다. LangChain 1.7.13은 2023-06-01 버전 헤더를 보냅니다.',
            ],
        ),
    ]


def request_settings(model):
    """모델 객체에 지정한 값 가운데 비어 있지 않은 것만 골라 API 요청 이름으로 바꿉니다."""
    fields = OPENAI_FIELDS if isinstance(model, ChatOpenAI) else CLAUDE_FIELDS
    settings = {}
    for option, api_name in fields.items():
        value = getattr(model, option)
        if value is not None:
            settings[api_name] = value
    return settings


def system_prompt_place(model):
    """시스템 프롬프트가 요청의 어디에 들어가는지 알려 줍니다."""
    if isinstance(model, ChatOpenAI):
        return 'input 목록의 첫 메시지(role: system)'
    return '메시지 목록과 따로 있는 system 필드'


if __name__ == '__main__':
    print(f'보낼 메시지 · 시스템: {MESSAGES[0].content} / 유저: {MESSAGES[1].content}')
    for title, model, notes in option_examples():
        print(f'\n== {title}')
        print(f'요청 값 · {request_settings(model)}')
        print(f'시스템 프롬프트 위치 · {system_prompt_place(model)}')
        print('연결 설정 · timeout=20초, max_retries=0 (요청 본문에는 들어가지 않습니다)')
        for note in notes:
            print(f'- {note}')
    print('\n실제 호출은 하지 않았습니다. 키를 넣고 model.invoke(MESSAGES)를 부르면 위 값으로 요청이 나갑니다.')
