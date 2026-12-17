from rich import print
from rich.console import Console
from rich.panel import Panel
from rich.text import Text

console = Console()
BLOCK_PREFIX = "Prompt blocked"


def print_agent_result(result):
    last = result["messages"][-1]
    last_text = last.content if isinstance(last.content, str) else str(last.content)
    # Blocked by the input guardrail: model never ran, no structured_response
    if last_text.startswith(BLOCK_PREFIX):
        console.print(
            Panel(
                Text(last_text, style="white"),
                title="[bold red]Blocked[/bold red]",
                border_style="red",
                padding=(1, 2),
            )
        )
        return
    
    response = result.get("structured_response")
    usage = result["messages"][-1].usage_metadata or {}

    answer = response.answer if response else "No response"

    content = Text()
    content.append(answer, style="white")

    content.append("\n\nInput: ", style="cyan")
    content.append(str(usage.get("input_tokens", 0)))

    content.append(" | Output: ", style="cyan")
    content.append(str(usage.get("output_tokens", 0)))

    content.append(" | Total: ", style="bold green")
    content.append(str(usage.get("total_tokens", 0)))

    console.print(
        Panel(
            content,
            title="[bold cyan]Agent Response[/bold cyan]",
            border_style="cyan",
            padding=(1, 2)
        )
    )