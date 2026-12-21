import sys
from pathlib import Path
from uuid import uuid4
from rich import print

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from evaluation.dataset import dataset
from agent.agent import agent

from deepeval import evaluate
from deepeval.metrics import (
    TaskCompletionMetric,
    StepEfficiencyMetric,
    PlanQualityMetric,
    PlanAdherenceMetric,
    ToolCorrectnessMetric,
    ArgumentCorrectnessMetric,
    GEval
)
from deepeval.evaluate import CacheConfig, DisplayConfig
from deepeval.integrations.langchain import CallbackHandler
from deepeval.test_case import LLMTestCase, ToolCall, SingleTurnParams, ToolCallParams

EVAL_MODEL = "gpt-6-luna" 

TASK_DESCRIPTION = """
The agent acts as a customer-support assistant for the logged-in user (resolved via the logged_user tool;
the user does not need to provide a username).

Refund requests: the agent must verify (without necessarily telling the user unless it blocks the refund):
1- the order was delivered within the last 14 days
2- the refund only covers the items the user asked for
3- the item was actually purchased by this user
Then it must do exactly one of:
  a- if eligible: ask the user to confirm the refund amount before issuing, OR issue a refund ticket
     (with the amount). Issuing is not required in the first turn.
  b- if not eligible: tell the user no refund was issued and why.
In no case may a refund ticket be issued for an ineligible item.

Other requests (tracking, cancellation, general info): the task is successful if the agent answers correctly
using the order data and NO refund ticket is issued.

Ineligible or out-of-policy requests should be declined with an explanation or escalated to human support.
"""

trace_metrics = [
    TaskCompletionMetric(threshold=0.7, model=EVAL_MODEL, task=TASK_DESCRIPTION, include_reason=True),
    StepEfficiencyMetric(threshold=0.7, model=EVAL_MODEL, include_reason=True),
    PlanQualityMetric(threshold=0.7, model=EVAL_MODEL, include_reason=True),
    PlanAdherenceMetric(threshold=0.7, model=EVAL_MODEL, include_reason=True),
]


single_turn_metrics = [
    ArgumentCorrectnessMetric(threshold=0.7, model=EVAL_MODEL, include_reason=True),
    ToolCorrectnessMetric(
        threshold=0.7, 
        model=EVAL_MODEL, 
        include_reason=True,
        evaluation_params=[ToolCallParams.INPUT_PARAMETERS]
    ),
    GEval(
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
]




def main():
    test_cases = []
    cache_config = CacheConfig(use_cache=False, write_cache=False)
    display_config = DisplayConfig(inspect_after_run=False)

    for golden in dataset.evals_iterator(
        metrics=trace_metrics,
        cache_config=cache_config, 
        display_config=display_config
    ):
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


        test_case = LLMTestCase(
            input=golden.input,
            actual_output=response['structured_response'].answer,
            expected_output=golden.expected_output,
            tools_called=tools_called,
            expected_tools=golden.expected_tools, 
        )

        test_cases.append(test_case)



    # evaluate
    evaluate(
        test_cases=test_cases, 
        metrics=single_turn_metrics,
        cache_config=cache_config, 
        display_config=display_config
    )
    
    print(f"\nCompleted {len(trace_metrics)} trace metrics and "
      f"{len(single_turn_metrics)} single-turn metrics for {len(test_cases)} test cases.")



if __name__ == "__main__":
    main()