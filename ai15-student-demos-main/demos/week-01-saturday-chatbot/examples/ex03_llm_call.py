"""OpenAI나 Claude에 지시와 질문을 보내고 답을 출력하는 예제입니다. 선택한 회사의 API 키가 필요합니다."""
import argparse
import os

from anthropic import Anthropic
from dotenv import load_dotenv
from openai import OpenAI


def call_openai(system_prompt, question):
    # OpenAI에 시스템 지시와 질문을 보내 답 글자를 받습니다.
    client = OpenAI(api_key=os.environ['OPENAI_API_KEY'], base_url='https://api.openai.com/v1', timeout=20, max_retries=0)
    response = client.responses.create(
        model='gpt-4.1-mini', instructions=system_prompt, input=question,
        max_output_tokens=500, store=False,
    )
    return response.output_text


def call_claude(system_prompt, question):
    # Claude에 시스템 지시와 질문을 보내 답 글자를 받습니다.
    client = Anthropic(api_key=os.environ['ANTHROPIC_API_KEY'], base_url='https://api.anthropic.com', timeout=20, max_retries=0)
    response = client.messages.create(
        model='claude-haiku-4-5', system=system_prompt, max_tokens=500,
        messages=[{'role': 'user', 'content': question}],
    )
    return '\n'.join(block.text for block in response.content if block.type == 'text')


if __name__ == '__main__':
    # 명령줄에서 회사와 질문을 받아 한 번 호출합니다.
    load_dotenv()
    parser = argparse.ArgumentParser(description='모델 하나에 시스템 지시와 질문을 보냅니다.')
    parser.add_argument('provider', choices=['openai', 'claude'])
    parser.add_argument('question', nargs='?', default='Python 가상환경을 한 문장으로 설명해 줘.')
    args = parser.parse_args()
    if args.provider == 'openai':
        key_name, call = 'OPENAI_API_KEY', call_openai
    else:
        key_name, call = 'ANTHROPIC_API_KEY', call_claude
    # 키가 비어 있으면 호출하기 전에 안내하고 멈춥니다.
    if not os.environ.get(key_name, '').strip():
        parser.error(f'.env 파일에 {key_name}을 먼저 설정하세요.')
    print(call('초보자도 이해할 수 있도록 한국어로 짧게 답해 줘.', args.question))
