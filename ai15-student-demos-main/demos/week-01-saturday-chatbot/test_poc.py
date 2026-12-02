"""챗봇 예제들이 API 키 없이 올바르게 동작하는지 확인하는 테스트입니다."""
import unittest
from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import patch

from examples.ex05_langchain_steps import answer as steps_answer, compare_prompts as steps_compare_prompts
from examples.ex06_langchain_pipeline import answer as pipeline_answer, compare_prompts
from examples.ex08_langchain_options import MESSAGES, option_examples, request_settings
from examples.ex09_memory import history_for
from examples.ex10_routing import build_graph
from langchain_core.messages import AIMessage
from langchain_core.runnables import RunnableLambda


class ChatbotTest(unittest.TestCase):
    def test_memory_demo_sends_name_with_final_question_only_with_memory(self):
        from examples.ex04_memory_compare import main

        output = StringIO()
        with patch.dict('os.environ', {}, clear=True), patch('examples.ex04_memory_compare.load_dotenv'), redirect_stdout(output):
            main(['--demo'])

        self.assertIn('샘플 모드', output.getvalue())
        without_memory, with_memory = output.getvalue().split('메모리 있음', 1)
        self.assertNotIn('민아', without_memory.rsplit('보낸 메시지 목록', 1)[-1].split('모델:', 1)[0])
        final_messages = with_memory.rsplit('보낸 메시지 목록', 1)[-1].split('모델:', 1)[0]
        self.assertIn('user: 제 이름은 민아입니다.', final_messages)
        self.assertIn('user: 제 이름이 뭐였죠?', final_messages)

    def test_manual_routes_once_and_auto_classifies_before_answering(self):
        calls = []

        def classify(question, previous):
            calls.append(('classify', question, previous['route']))
            return 'coding'

        def daily(question, history):
            calls.append(('daily', question, history))
            return '일상 답변'

        def coding(question, history):
            calls.append(('coding', question, history))
            return '코딩 답변'

        graph = build_graph(classify, daily, coding)
        turns = [
            {'route': 'daily', 'question': '식단', 'answer': '김밥'},
            {'route': 'coding', 'question': '함수란?', 'answer': '묶어 둔 코드'},
        ]
        self.assertEqual(graph.invoke({'mode': 'daily', 'question': '메뉴', 'turns': turns})['answer'], '일상 답변')
        self.assertEqual(graph.invoke({'mode': 'coding', 'question': '함수', 'turns': turns})['answer'], '코딩 답변')
        self.assertEqual(graph.invoke({'mode': 'auto', 'question': '더 자세히', 'turns': turns})['route'], 'coding')
        self.assertEqual(calls, [
            ('daily', '메뉴', [('human', '식단'), ('ai', '김밥')]),
            ('coding', '함수', [('human', '함수란?'), ('ai', '묶어 둔 코드')]),
            ('classify', '더 자세히', 'coding'),
            ('coding', '더 자세히', [('human', '함수란?'), ('ai', '묶어 둔 코드')]),
        ])

    def test_memory_uses_the_three_most_recent_turns_of_the_chosen_route(self):
        turns = [{'route': 'daily', 'question': str(index), 'answer': '답'} for index in range(5)]
        turns.insert(3, {'route': 'coding', 'question': '코드', 'answer': 'print()'})
        self.assertEqual([content for role, content in history_for(turns, 'daily') if role == 'human'], ['2', '3', '4'])
        self.assertEqual(history_for(turns, 'coding'), [('human', '코드'), ('ai', 'print()')])

    def test_ab_keeps_model_and_question_fixed_and_changes_only_system_prompt(self):
        inputs = []

        def record(prompt):
            inputs.append([(item.type, item.content) for item in prompt.to_messages()])
            return AIMessage(content=f'응답 {len(inputs)}')

        self.assertEqual(compare_prompts(RunnableLambda(record), '식단 기록', '간단히', '항목별로'), ('응답 1', '응답 2'))
        self.assertEqual(inputs, [
            [('system', '간단히'), ('human', '식단 기록')],
            [('system', '항목별로'), ('human', '식단 기록')],
        ])

    def test_steps_version_gives_the_same_result_as_the_pipeline_version(self):
        def show(value):
            return AIMessage(content=' | '.join(f'{item.type}:{item.content}' for item in value.to_messages()))

        model = RunnableLambda(show)
        history = [('human', '이전 질문'), ('ai', '이전 답')]
        self.assertEqual(
            steps_answer(model, '간단히', '식단 기록', history),
            pipeline_answer(model, '간단히', '식단 기록', history),
        )
        self.assertEqual(
            steps_compare_prompts(model, '식단 기록', '간단히', '항목별로'),
            compare_prompts(model, '식단 기록', '간단히', '항목별로'),
        )

    def test_option_example_shows_the_same_values_langchain_puts_in_the_request(self):
        # 네트워크 없이 LangChain이 만드는 요청 본문과 예제가 출력하는 이름·값을 맞춰 봅니다.
        for title, model, _ in option_examples():
            payload = model._get_request_payload(MESSAGES)
            payload.update(payload.pop('extra_body', None) or {})
            for key, value in (payload.pop('output_config', None) or {}).items():
                payload[f'output_config.{key}'] = value
            for name, value in request_settings(model).items():
                self.assertEqual(payload.get(name), value, f'{title} · {name}')
