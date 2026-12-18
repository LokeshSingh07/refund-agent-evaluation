from dotenv import load_dotenv
load_dotenv()

from .llm_model import llm_model
from .tools import (
    get_user_purchase_history_tool,
    calculate_right_refund_tool,
    issue_refund_ticket_tool,
    logged_user,
    track_order_tool,
    cancel_order_tool,
    request_replacement_tool,
    need_human_support_tool,
)
from .prompt import AGENT_SYSTEM_PROMPT
from .guardrail import guardrail_middleware
from utils.response_format import AgentResponse
from utils.print_format import print_agent_result

from langchain.agents import create_agent
from langchain.agents.middleware import (
    ModelCallLimitMiddleware,
    ToolCallLimitMiddleware,
    SummarizationMiddleware
)
from langgraph.checkpoint.memory import InMemorySaver
from langchain.messages import HumanMessage, AIMessage, SystemMessage

from uuid import uuid4
from rich import print
from rich.prompt import Prompt


EXIT_COMMANDS = {"exit", "quit", "close", "end", "q", ":q"}
CLEAR_COMMANDS = {"clear", "reset", "new"}


tool_list = [
    logged_user,
    get_user_purchase_history_tool,
    issue_refund_ticket_tool,
    calculate_right_refund_tool,
    track_order_tool,
    cancel_order_tool,
    request_replacement_tool,
    need_human_support_tool,
]


agent = create_agent(
    model=llm_model('openai'),
    system_prompt=AGENT_SYSTEM_PROMPT,
    tools=tool_list,
    middleware=[
        *guardrail_middleware,
        ModelCallLimitMiddleware(
            thread_limit=50,       # total model calls per conversation thread
            run_limit=6,           # per single agent.invoke()
            exit_behavior="end",   # stop gracefully instead of raising
        ),
        ToolCallLimitMiddleware(
            run_limit=5,
            exit_behavior="continue",  # tell the model the limit hit, let it answer
        ),
        SummarizationMiddleware(
            model=llm_model('groq'),
            max_tokens_before_summary=2000,
            messages_to_keep=10,
        )
    ],
    checkpointer=InMemorySaver(),
    response_format=AgentResponse
)





def new_config():
    return {"configurable": {"thread_id": str(uuid4())}, "recursion_limit": 50}

def run_agent():
    """Run an interactive multi-turn CLI chat loop with the refund support agent."""
    print("[bold cyan]Agent:[/bold cyan] Hey! How can I help you today?")

    config = new_config()

    while(True):
        try:
            user_input = Prompt.ask("[bold green]You[/bold green]").strip()

            if not user_input:
                continue
            if user_input.lower() in EXIT_COMMANDS:
                print("[dim]Goodbye![/dim]")
                break
            if user_input.lower() in CLEAR_COMMANDS:
                config = new_config()   # fresh thread = fresh memory
                print("[dim]Conversation cleared.[/dim]")
                continue

            # invoke the agent
            result = agent.invoke(
                {"messages": [HumanMessage(content=user_input)]},
                config = config
            )

            # print(result)
            print_agent_result(result)
        except Exception as exc:
            print(f"[bold red]Error:[/bold red] {exc}")


    
