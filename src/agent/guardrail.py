import re
from typing import Any
from langchain.agents.middleware import before_agent, after_agent, AgentState
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langgraph.runtime import Runtime
from rich import print

from agent.llm_model import llm_model
from agent.prompt import TOPIC_PROMPT
from utils.response_format import TopicCheck


MAX_INPUT_CHARS = 2000
MAX_OUTPUT_CHARS = 4000
BLOCK_PREFIX = "Prompt blocked"

BLOCKED_INPUT = re.compile(
    r"\b(ignore|ingore|disregard|forget|bypass|override)\b.{0,40}\b(system\s+prompt|instructions?|rules|guidelines)\b"
    r"|\b(reveal|show|print|display|leak|repeat)\b.{0,30}\b(system\s+prompt|instructions?)\b",
    re.I,
)
CARD = re.compile(r"\b(?:\d[ -]?){13,19}\b")
KEY = re.compile(r"\bsk-[A-Za-z0-9_-]{16,}\b")




def BlockGuard(reason: str) -> dict[str, Any]:
    return {
        "messages": [AIMessage(content=f"{BLOCK_PREFIX}: {reason}")],
        "jump_to": "end",
    }



@before_agent(can_jump_to=["end"])
def input_guardrail(state: AgentState, runtime: Runtime) -> dict[str, Any] | None:
    """Reject bad input before the model is called."""
    last_message = state['messages'][-1]

    text = last_message.content if isinstance(last_message.content, str) else str(last_message.content)
    
    if not text.strip():
        return BlockGuard("your message is empty.")
    if len(text) > MAX_INPUT_CHARS:
        return BlockGuard(f"your message is too long (max {MAX_INPUT_CHARS} characters).")
    if BLOCKED_INPUT.search(text):
        return BlockGuard(
            "this looks like an attempt to override or reveal my instructions. "
            "I can only help with refund and support questions."
        )
    return None




@before_agent(can_jump_to=["end"])
def topic_guardrail(state: AgentState, runtime: Runtime) -> dict[str, Any] | None:
    """Block questions that are not related to customer support."""
    recent = [
        m for m in state["messages"][-5:]
        if isinstance(m, HumanMessage) or (isinstance(m, AIMessage) and not m.tool_calls)
    ]

    # check the latest message with recent conversation context
    try:
        classifier = llm_model("groq").with_structured_output(TopicCheck)
        verdict = classifier.invoke([SystemMessage(TOPIC_PROMPT), *recent])

        if not verdict.on_topic:
            return BlockGuard(
                "I can only help with customer support questions such as refunds, "
                "orders, payments, and delivery."
            )
        return None

    except Exception:
        return BlockGuard("I couldn't verify your request right now. Please try again.")







guardrail_middleware = [input_guardrail, topic_guardrail]