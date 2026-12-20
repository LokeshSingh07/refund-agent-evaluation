import sys
from pathlib import Path
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from evaluation.dataset import dataset
from agent.agent import agent

from deepeval.metrics import GEval
from deepeval.integrations.langchain import CallbackHandler
from deepeval.test_case import LLMTestCase, ToolCall, SingleTurnParams
from deepeval import evaluate
from rich import print


test_cases = []

for golden in dataset.goldens:
    response = agent.invoke(
        {"messages": [{"role": "user", "content": golden.input}]},
        config={
            "configurable": {"thread_id": str(uuid4())},
            "callbacks": [CallbackHandler()]
        }
    )

    # print(response)
    tools_called = []

    for message in response['messages']:
        for tool_call in getattr(message, 'tool_calls', []) or []:
            tools_called.append(
                ToolCall(name=tool_call['name'], input_parameters=tool_call['args'])
            )

    print('\n\n Tools : ', tools_called)

    test_case = LLMTestCase(
        input=golden.input,
        actual_output=response['structured_response'].answer,
        expected_output=golden.expected_output,
        # tools_called=tools_called,
        # expected_tools=golden.expected_tools,
    )

    test_cases.append(test_case)




metrics = GEval(
    name='Answer Correctness',
    threshold=0.8,
    model='gpt-6-luna',
    verbose_mode=True,
    evaluation_params=[
        SingleTurnParams.INPUT,
        SingleTurnParams.ACTUAL_OUTPUT,
        SingleTurnParams.EXPECTED_OUTPUT,
    ],
    evaluation_steps=[
        "make sure that the actual output and the expected output have the same logical conclusion"
    ]
)

# evaluate
evaluate(test_cases=test_cases, metrics=[metrics])