# Agent Evaluation

A LangChain-based **Customer Support Agent** with guardrails, a local mock order database, and a full **DeepEval** evaluation suite.

## Features

- **Customer Support Workflows** (`src/agent/tools.py`):
  - **Order Tracking**: Check live status (`processing`, `shipped`, `delivered`, `cancelled`, `returned`, `refunded`, `replacement_requested`).
  - **Order Cancellation**: Cancel `processing` orders and update order state in memory.
  - **Refunds**: Verify 14-day return-window eligibility, calculate item-level refund totals, and issue refund tickets.
  - **Replacements**: Validate eligibility and create replacement requests for delivered orders.
  - **Human Escalation**: Escalate complex or out-of-policy cases via `need_human_support_tool`.
- **Guardrails & Middleware** (`src/agent/guardrail.py`, `src/agent/agent.py`):
  - Input length & prompt-injection filtering (`input_guardrail`).
  - Context-aware topic adherence filter (`topic_guardrail`).
  - `ModelCallLimitMiddleware`, `ToolCallLimitMiddleware`, and `SummarizationMiddleware`.
  - Structured output (`AgentResponse`) and multi-turn thread memory (`InMemorySaver`).
- **Mock Order Store** (`src/db/`):
  - 10 mock users and 27 orders across multiple statuses and payment methods.
- **DeepEval Evaluation Suite** (`src/evaluation/`):
  - **Open metrics**: `task_completion`, `step_efficiency`, `plan_quality`, `plan_adherence`
  - **Closed metrics**: `tool_correctness`, `argument_correctness`, `answer_correctness`
  - See [src/evaluation/eval.md](src/evaluation/eval.md) for metric details.

## Evaluation Metrics

All metrics are implemented using **DeepEval** (with LangChain `CallbackHandler` tracing) against test cases in [src/evaluation/dataset.py](src/evaluation/dataset.py) and can be run together via [src/evaluation/eval_all.py](src/evaluation/eval_all.py).

### Open Metrics (Reference-Free / Trace-Based)

| Metric | Class | What It Checks | Script |
| :--- | :--- | :--- | :--- |
| **Task Completion** | `TaskCompletionMetric` | Whether the agent achieved the user's goal (e.g., checked 14-day eligibility, issued/declined refund, or tracked/cancelled an order) against `TASK_DESCRIPTION`. | [task_completion.py](src/evaluation/task_completion.py) |
| **Step Efficiency** | `StepEfficiencyMetric` | Whether the agent solved the request with minimal, non-redundant tool calls and no wasted loops. | [step_efficiency.py](src/evaluation/step_efficiency.py) |
| **Plan Quality** | `PlanQualityMetric` | Whether the agent's execution plan is logical and well-ordered (e.g., `logged_user` → `calculate_right_refund_tool` → `issue_refund_ticket_tool`). | [plan_quality.py](src/evaluation/plan_quality.py) |
| **Plan Adherence** | `PlanAdherenceMetric` | Whether the agent actually followed its stated/intended plan during tool execution. | [plan_adherence.py](src/evaluation/plan_adherence.py) |

### Closed Metrics (Ground-Truth / Dataset-Based)

| Metric | Class | What It Checks | Script |
| :--- | :--- | :--- | :--- |
| **Tool Correctness** | `ToolCorrectnessMetric` | Compares `tools_called` against `expected_tools` in `Golden` to verify the right tools were chosen. | [tool_correctness.py](src/evaluation/tool_correctness.py) |
| **Argument Correctness** | `ArgumentCorrectnessMetric` | Verifies the arguments passed to each tool (`user_id`, `order_id`, `items`, `refund_amount`) match the request and context. | [argument_correctness.py](src/evaluation/argument_correctness.py) |
| **Answer Correctness** | `GEval` | Compares `actual_output` against `expected_output` to ensure key facts (order ID, status, refund amount, or denial reason) are accurate. | [answer_correctness.py](src/evaluation/answer_correctness.py) |

## Project Structure

```text
src/
├── agent/
│   ├── agent.py              # Agent setup, middleware, and interactive CLI loop
│   ├── guardrail.py          # Input & context-aware topic guardrails
│   ├── llm_model.py          # LLM provider factory (OpenAI / Groq)
│   ├── prompt.py             # System & topic classification prompts
│   └── tools.py              # Support tools (tracking, cancel, refund, replace, escalate)
├── db/
│   ├── data.py               # Mock users and purchase history
│   └── db.py                 # Lookup and order status update helpers
├── evaluation/
│   ├── dataset.py            # DeepEval Golden dataset
│   ├── eval_all.py           # Run all evaluation metrics together
│   ├── task_completion.py    # Open metric: TaskCompletionMetric
│   ├── step_efficiency.py    # Open metric: StepEfficiencyMetric
│   ├── plan_quality.py       # Open metric: PlanQualityMetric
│   ├── plan_adherence.py     # Open metric: PlanAdherenceMetric
│   ├── tool_correctness.py   # Closed metric: ToolCorrectnessMetric
│   ├── argument_correctness.py # Closed metric: ArgumentCorrectnessMetric
│   ├── answer_correctness.py # Closed metric: Answer correctness
│   └── eval.md               # Quick reference for DeepEval metrics
├── utils/
│   ├── logger.py             # Logging configuration
│   ├── print_format.py       # Rich terminal output formatting
│   └── response_format.py    # Pydantic schemas (AgentResponse, TopicCheck)
└── main.py                   # Application entry point
```

## Setup

1. Create and activate a virtual environment (Python 3.12+):
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Configure your environment variables in `.env` (e.g., `OPENAI_API_KEY`, `GROQ_API_KEY`).

## Usage

### Run the Interactive Agent
```bash
PYTHONPATH=src python -m main
```

### Run Evaluations
Run all metrics:
```bash
PYTHONPATH=src python -m evaluation.eval_all
```

Or run a specific metric:
```bash
PYTHONPATH=src python -m evaluation.task_completion
PYTHONPATH=src python -m evaluation.tool_correctness
```

## Author & Developer

**Lokesh Singh**
Full-Stack Developer who handles the boring stuff so users don't have to. 😄

- **Portfolio**: [codewithlokesh.com](https://codewithlokesh.com)
- **GitHub**: [@LokeshSingh07](https://github.com/LokeshSingh07)
