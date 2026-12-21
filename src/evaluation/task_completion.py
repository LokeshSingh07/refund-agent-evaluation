import sys
from pathlib import Path
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from evaluation.dataset import dataset
from agent.agent import agent


from deepeval.metrics import TaskCompletionMetric
from deepeval.integrations.langchain import CallbackHandler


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

# Initialize metric
task_completion = TaskCompletionMetric(
    threshold=0.7, 
    model="gpt-6-luna",
    task=TASK_DESCRIPTION,
    include_reason=True
)


# Loop through dataset
for golden in dataset.evals_iterator(metrics=[task_completion]):
    agent.invoke(
        {"messages": [{"role": "user", "content": golden.input}]},
        config={
            "configurable": {"thread_id": str(uuid4())},
            "callbacks": [CallbackHandler()]
        }
    )