"""같은 질문에 이전 대화를 함께 보내면 답이 어떻게 달라지는지 확인합니다."""
import argparse
import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI, OpenAIError

SYSTEM_PROMPT = "처음 만나면 이름을 물어보세요. 답은 한국어로 한 문장만 말해 주세요."


def ask(client, question, sample_answer, history):
    # 메모리를 켜면 이전 질문과 답 뒤에 이번 질문을 붙입니다.
    message = {"role": "user", "content": question}
    messages = (history or []) + [message]
    # 모델에 넘기는 지시와 메시지를 콘솔에 먼저 표시합니다.
    print("\n보낸 메시지 목록")
    print(f"  system: {SYSTEM_PROMPT}")
    for message in messages:
        print(f"  {message['role']}: {message['content']}")

    answer = sample_answer
    if client is not None:
        response = client.responses.create(
            model="gpt-4.1-mini", instructions=SYSTEM_PROMPT, input=messages,
            max_output_tokens=100, store=False,
        )
        answer = response.output_text
    print(f"모델: {answer}")
    if history is not None:
        history.extend([message, {"role": "assistant", "content": answer}])


def main(argv=None):
    parser = argparse.ArgumentParser(description="같은 대화를 메모리 없이, 그리고 메모리와 함께 실행합니다.")
    parser.add_argument("--demo", action="store_true", help="이름을 민아로 정해 입력 없이 실행합니다.")
    args = parser.parse_args(argv)
    load_dotenv(Path(__file__).resolve().parents[1] / ".env")
    key = os.getenv("OPENAI_API_KEY", "").strip()
    client = OpenAI(api_key=key, base_url="https://api.openai.com/v1", timeout=20, max_retries=0) if key else None
    print("API 모드" if client else "샘플 모드 · 정해 둔 답을 보여 줍니다.")

    for remember, mode in [(False, "메모리 없음"), (True, "메모리 있음")]:
        print(f"\n=== {mode} ===")
        history = [] if remember else None
        try:
            ask(client, "안녕하세요!", "안녕하세요, 이름이 어떻게 되시나요?", history)
            name = "민아" if args.demo else input("이름을 입력하세요: ").strip()
            ask(client, f"제 이름은 {name}입니다.", f"{name}님, 반갑습니다!", history)
            sample_answer = f"{name}님이에요." if remember else "이름이 어떻게 되시나요?"
            ask(client, "제 이름이 뭐였죠?", sample_answer, history)
        except OpenAIError as error:
            parser.exit(1, f"OpenAI 호출에 실패했습니다 ({type(error).__name__}).\n")


if __name__ == "__main__":
    main()
