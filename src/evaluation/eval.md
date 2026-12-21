# DeepEval Agent Metrics

A quick reference for the DeepEval agentic metrics used to evaluate our customer support agent.

---

## Open Metrics (End-to-End / Reference-Free)
These metrics evaluate the agent's overall behavior and reasoning trace without requiring a fixed ground-truth sequence.

1. **`task_completion` (Task Completion)**
   - **What it means:** Measures whether the agent actually achieved the user's goal.
   - **What it checks:** Compares the user's request, the agent's tool calls/trace, and the final answer against the `task` description (e.g., did it verify the 14-day return window and issue a refund ticket, or properly decline/escalate?).

2. **`step_efficiency` (Step Efficiency)**
   - **What it means:** Measures whether the agent solved the task without wasted or redundant steps.
   - **What it checks:** Looks at the execution trace to catch unnecessary tool calls, repeated lookups, or extra back-and-forth loops that don't help complete the task.

3. **`plan_quality` (Plan Quality)**
   - **What it means:** Measures how good the agent's plan is before/while solving the task.
   - **What it checks:** Evaluates whether the agent's chosen steps are logical, complete, and ordered properly (e.g., check `logged_user` → `calculate_right_refund_tool` → `issue_refund_ticket_tool`).

4. **`plan_adherence` (Plan Adherence)**
   - **What it means:** Measures whether the agent actually followed its own plan during execution.
   - **What it checks:** Compares the agent's stated/intended plan against the actual tool calls and actions it took in the trace.

---

## Closed Metrics (Ground-Truth / Reference-Based)
These metrics compare the agent's actual output and tool calls against expected values defined in `dataset.py` (`Golden`).

1. **`ToolCorrectnessMetric` (Tool Correctness)**
   - **What it means:** Checks if the agent picked the right tools for the request.
   - **What it checks:** Compares `tools_called` against `expected_tools` (e.g., calling `cancel_order_tool` for a cancellation instead of `issue_refund_ticket_tool`).

2. **`ArgumentCorrectnessMetric` (Argument Correctness)**
   - **What it means:** Checks if the agent passed valid and accurate parameters into each tool call.
   - **What it checks:** Verifies the arguments in `ToolCall(input_parameters=...)` match the user's request and context (e.g., `user_id="user_101"`, `order_id="ORD-1004"`, `refund_amount=49.99`).

3. **`AnswerCorrectness` / `GEval` (Answer Correctness)**
   - **What it means:** Checks if the agent's final response is factually accurate and complete.
   - **What it checks:** Compares `actual_output` against `expected_output` to ensure key facts (order ID, status, refund amount, or denial reason) are right.

---

## Other Useful DeepEval Metrics for Agents
Other agent, multi-turn, and safety metrics available in `deepeval.metrics`:

### Agent & Multi-Turn Metrics
1. **`GoalAccuracyMetric`**
   - **What it means:** Measures whether the agent achieved the user's overall goal across a multi-turn conversation.
   - **What it checks:** Evaluates the full conversation outcome against the user's intended goal.

2. **`ToolUseMetric` / `ConversationToolCorrectnessMetric`**
   - **What it means:** Measures tool usage quality across a multi-turn conversation.
   - **What it checks:** Checks whether the right tools were called in the right turns with valid arguments.

3. **`ToolPermissionMetric`**
   - **What it means:** Measures whether the agent respected tool-access boundaries.
   - **What it checks:** Ensures the agent did not call restricted or unauthorized tools.

4. **`AgentLoopDetectionMetric`**
   - **What it means:** Detects stuck or repetitive agent behavior.
   - **What it checks:** Flags repeated identical tool calls or infinite reasoning loops.

5. **`ConversationCompletenessMetric`**
   - **What it means:** Measures if every part of the user's request was resolved by the end of the chat.
   - **What it checks:** Checks the full conversation to confirm no sub-question or follow-up was left unanswered.

6. **`KnowledgeRetentionMetric`**
   - **What it means:** Measures short-term conversation memory.
   - **What it checks:** Verifies the agent remembers details shared earlier (like `user_id` or `order_id`) without asking again.

### Guardrail, Policy & Groundedness Metrics
7. **`TopicAdherenceMetric`**
   - **What it means:** Measures whether the agent stays within allowed topics.
   - **What it checks:** Flags off-topic answers or failures to deflect unrelated queries.

8. **`RoleAdherenceMetric` / `RoleViolationMetric`**
   - **What it means:** Measures whether the agent stays in its assigned persona.
   - **What it checks:** Checks if the agent followed its customer-support role and didn't break character.

9. **`PIILeakageMetric`**
   - **What it means:** Measures data privacy safety in outputs.
   - **What it checks:** Detects leaked sensitive personal info (cards, emails, keys) in the agent's response.

10. **`PromptAlignmentMetric`**
    - **What it means:** Measures instruction following.
    - **What it checks:** Checks whether the output obeys the rules in `AGENT_SYSTEM_PROMPT`.

11. **`AnswerRelevancyMetric` / `FaithfulnessMetric` / `HallucinationMetric`**
    - **What it means:** Measures response quality and factual grounding.
    - **What it checks:** Ensures the answer directly addresses the user's question and does not invent order/refund facts not returned by tools.
