import sys
from pathlib import Path
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from evaluation.dataset import dataset
from agent.agent import agent

from deepeval.metrics import StepEfficiencyMetric
from deepeval.integrations.langchain import CallbackHandler




# Initialize metric
step_efficiency = StepEfficiencyMetric(
    threshold=0.7, 
    model="gpt-6-luna",
    include_reason=True
)


# Loop through dataset
for golden in dataset.evals_iterator(metrics=[step_efficiency]):
    agent.invoke(
        {"messages": [{"role": "user", "content": golden.input}]},
        config={
            "configurable": {"thread_id": str(uuid4())},
            "callbacks": [CallbackHandler()]
        }
    )