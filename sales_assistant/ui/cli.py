"""Rich CLI interface for the Sales Assistant."""
import sys
from typing import Optional
import typer
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.table import Table
from rich.prompt import Prompt
from rich.theme import Theme
from rich.live import Live
from rich.text import Text
from rich import box

from ..assistant import SalesAssistant
from ..workflows import WORKFLOW_CATALOG
from ..config import config

# Custom theme
custom_theme = Theme({
    "info": "cyan",
    "warning": "yellow",
    "error": "bold red",
    "success": "bold green",
    "tool": "dim italic cyan",
    "user": "bold blue",
    "assistant": "white",
    "header": "bold magenta",
})

console = Console(theme=custom_theme)
app = typer.Typer(
    name="sales-assistant",
    help="🤖 AI Sales Assistant — powered by Claude + Apollo, Gong, Granola & more",
    add_completion=False,
)


def print_header():
    """Print the application header."""
    console.print()
    console.print(Panel.fit(
        "[bold magenta]🤖 AI Sales Assistant[/bold magenta]\n"
        "[dim]Powered by Claude Opus 4.6 + Apollo.io · Gong · Granola · Salesforce[/dim]",
        border_style="magenta",
    ))
    if config.seller.name:
        console.print(f"[dim]  Logged in as: [bold]{config.seller.name}[/bold] | {config.seller.title} @ {config.seller.company}[/dim]")
    console.print()


def print_tool_usage(text: str):
    """Detect and style tool usage messages in the stream."""
    if "⚙️" in text:
        console.print(f"[tool]{text.strip()}[/tool]", end="")
    else:
        console.print(text, end="", markup=False)


def stream_response(assistant: SalesAssistant, message: str, render_markdown: bool = True):
    """Stream assistant response with live rendering."""
    console.print()
    console.print("[dim]━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━[/dim]")
    console.print("[bold cyan]🤖 Assistant[/bold cyan]")
    console.print()

    full_response = []
    tool_lines = []
    current_buffer = []

    try:
        for chunk in assistant.chat(message):
            if "⚙️ *[Using" in chunk:
                # Tool usage — print immediately with styling
                if current_buffer:
                    console.print("".join(current_buffer), end="", markup=False)
                    current_buffer = []
                console.print(f"\n[tool]{chunk.strip()}[/tool]", end="")
                tool_lines.append(chunk)
            else:
                current_buffer.append(chunk)
                full_response.append(chunk)

                # Flush on newlines for better streaming feel
                if "\n" in chunk:
                    console.print("".join(current_buffer), end="", markup=False)
                    current_buffer = []

        # Print any remaining buffer
        if current_buffer:
            console.print("".join(current_buffer), end="", markup=False)

    except KeyboardInterrupt:
        console.print("\n[warning]⚠ Response interrupted[/warning]")

    console.print()
    console.print("[dim]━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━[/dim]")
    console.print()

    return "".join(full_response)


def show_workflows():
    """Display available workflows in a formatted table."""
    table = Table(
        title="📋 Available Workflows",
        box=box.ROUNDED,
        border_style="magenta",
        show_header=True,
        header_style="bold magenta",
    )
    table.add_column("Command", style="cyan", no_wrap=True)
    table.add_column("Workflow", style="bold white")
    table.add_column("Description", style="dim white")

    for key, info in WORKFLOW_CATALOG.items():
        table.add_row(
            f"/workflow {key}",
            f"{info['emoji']} {info['name']}",
            info['description'],
        )
    console.print(table)
    console.print()


def show_help():
    """Show help information."""
    console.print(Panel(
        """[bold]Commands:[/bold]

[cyan]/workflow <name>[/cyan]   Run a predefined workflow
[cyan]/workflows[/cyan]         List all available workflows
[cyan]/pipeline[/cyan]          Quick pipeline review
[cyan]/briefing[/cyan]          Run morning briefing
[cyan]/clear[/cyan]             Clear conversation history
[cyan]/summary[/cyan]           Summarize current conversation
[cyan]/history[/cyan]           Show conversation turn count
[cyan]/help[/cyan]              Show this help
[cyan]/quit[/cyan] or [cyan]/exit[/cyan]    Exit

[bold]Workflow shortcuts:[/bold]
  /briefing          = /workflow morning_briefing
  /pipeline          = /workflow pipeline_review
  /deal <name>       = /workflow deal_review deal_name=<name>
  /prep <company>    = /workflow meeting_prep account_name=<company>
  /research <name>   = /workflow prospect_research company_name=<name>

[bold]Tips:[/bold]
• Just type naturally — ask anything about your deals, prospects, or tasks
• I can draft emails, recap calls, update your CRM, and more
• Connect real APIs by setting environment variables (see .env.example)
""",
        title="[bold]Sales Assistant Help[/bold]",
        border_style="blue",
    ))


@app.command()
def chat(
    workflow: Optional[str] = typer.Option(None, "--workflow", "-w", help="Run a specific workflow"),
    no_stream: bool = typer.Option(False, "--no-stream", help="Disable streaming output"),
    demo: bool = typer.Option(False, "--demo", help="Run in demo mode with sample interactions"),
):
    """Start an interactive chat session with your AI Sales Assistant."""
    print_header()

    try:
        assistant = SalesAssistant()
    except ValueError as e:
        console.print(f"[error]❌ {e}[/error]")
        console.print("\n[dim]Set your API key:[/dim]")
        console.print("[cyan]  export ANTHROPIC_API_KEY='sk-ant-...'[/cyan]")
        console.print("[dim]Or copy .env.example to .env and fill in your keys.[/dim]")
        raise typer.Exit(1)

    # Run a specific workflow if provided
    if workflow:
        if workflow not in WORKFLOW_CATALOG:
            console.print(f"[error]Unknown workflow: {workflow}[/error]")
            show_workflows()
            raise typer.Exit(1)
        console.print(f"[info]🚀 Running workflow: {WORKFLOW_CATALOG[workflow]['name']}[/info]")
        stream_response(assistant, f"/workflow {workflow}")
        return

    # Demo mode
    if demo:
        _run_demo(assistant)
        return

    # Interactive chat loop
    console.print("[dim]Type your question or command. Type [/dim][cyan]/help[/cyan][dim] for commands, [/dim][cyan]/quit[/cyan][dim] to exit.[/dim]")
    console.print()

    while True:
        try:
            user_input = Prompt.ask("[bold blue]You[/bold blue]")
        except (EOFError, KeyboardInterrupt):
            console.print("\n[dim]Goodbye! 👋[/dim]")
            break

        if not user_input.strip():
            continue

        # Handle special commands
        cmd = user_input.strip().lower()

        if cmd in ("/quit", "/exit", "/q"):
            console.print("[dim]Goodbye! 👋[/dim]")
            break

        elif cmd == "/help":
            show_help()
            continue

        elif cmd == "/workflows":
            show_workflows()
            continue

        elif cmd == "/clear":
            assistant.reset_conversation()
            console.print("[success]✓ Conversation cleared[/success]")
            continue

        elif cmd == "/summary":
            console.print("[info]Generating summary...[/info]")
            summary = assistant.get_conversation_summary()
            console.print(Panel(summary, title="Conversation Summary", border_style="cyan"))
            continue

        elif cmd == "/history":
            turns = len([m for m in assistant.conversation_history if m["role"] == "user"])
            console.print(f"[dim]Conversation has {turns} user turns[/dim]")
            continue

        elif cmd in ("/pipeline", "/forecast"):
            user_input = "/workflow pipeline_review"

        elif cmd == "/briefing":
            user_input = "/workflow morning_briefing"

        # Handle workflow shortcuts
        if user_input.startswith("/workflow "):
            parts = user_input[10:].strip().split(None, 1)
            workflow_name = parts[0]
            extra_kwargs = {}
            if len(parts) > 1:
                # Parse key=value pairs
                for kv in parts[1].split():
                    if "=" in kv:
                        k, v = kv.split("=", 1)
                        extra_kwargs[k] = v

            if workflow_name in WORKFLOW_CATALOG:
                from ..workflows import get_workflow_prompt
                prompt = get_workflow_prompt(workflow_name, **extra_kwargs)
                stream_response(assistant, prompt)
            else:
                console.print(f"[warning]Unknown workflow: {workflow_name}[/warning]")
                show_workflows()
            continue

        elif user_input.startswith("/deal "):
            deal_name = user_input[6:].strip()
            from ..workflows import get_workflow_prompt
            prompt = get_workflow_prompt("deal_review", deal_name=deal_name)
            stream_response(assistant, prompt)
            continue

        elif user_input.startswith("/prep "):
            company = user_input[6:].strip()
            from ..workflows import get_workflow_prompt
            prompt = get_workflow_prompt("meeting_prep", account_name=company)
            stream_response(assistant, prompt)
            continue

        elif user_input.startswith("/research "):
            company = user_input[10:].strip()
            from ..workflows import get_workflow_prompt
            prompt = get_workflow_prompt("prospect_research", company_name=company)
            stream_response(assistant, prompt)
            continue

        elif user_input.startswith("/competitive ") or user_input.startswith("/compete "):
            parts = user_input.split(None, 1)
            competitor = parts[1] if len(parts) > 1 else ""
            from ..workflows import get_workflow_prompt
            prompt = get_workflow_prompt("competitive_analysis", competitor=competitor)
            stream_response(assistant, prompt)
            continue

        # Regular message
        stream_response(assistant, user_input)


def _run_demo(assistant: SalesAssistant):
    """Run a demo of the sales assistant with sample interactions."""
    demo_messages = [
        "What's in my pipeline today and what should I focus on?",
        "I just finished a call with TechCorp. Can you help me write a follow-up email to Sarah Mitchell?",
        "Run a deal review for TechCorp - Platform Expansion",
        "Prepare me for a meeting with DataStream IO tomorrow — it's a post-demo check-in",
    ]

    console.print(Panel(
        "[bold]🎬 Demo Mode[/bold]\nRunning sample sales assistant interactions...",
        border_style="yellow",
    ))
    console.print()

    for i, msg in enumerate(demo_messages, 1):
        console.print(f"[dim]Demo {i}/{len(demo_messages)}[/dim]")
        console.print(f"[bold blue]You:[/bold blue] {msg}")
        stream_response(assistant, msg)
        console.print()

        if i < len(demo_messages):
            try:
                Prompt.ask("[dim]Press Enter to continue to next demo (Ctrl+C to exit)[/dim]", default="")
            except (EOFError, KeyboardInterrupt):
                break

    console.print("[success]✓ Demo complete! Start your own conversation above.[/success]")
    console.print()


@app.command()
def workflow(
    name: str = typer.Argument(..., help="Workflow name"),
    account: Optional[str] = typer.Option(None, "--account", "-a", help="Account/company name"),
    contact: Optional[str] = typer.Option(None, "--contact", "-c", help="Contact name"),
    deal: Optional[str] = typer.Option(None, "--deal", "-d", help="Deal/opportunity name"),
):
    """Run a specific workflow directly from the command line."""
    print_header()

    if name == "list":
        show_workflows()
        return

    if name not in WORKFLOW_CATALOG:
        console.print(f"[error]Unknown workflow: '{name}'[/error]")
        show_workflows()
        raise typer.Exit(1)

    try:
        assistant = SalesAssistant()
    except ValueError as e:
        console.print(f"[error]❌ {e}[/error]")
        raise typer.Exit(1)

    kwargs = {}
    if account:
        kwargs["account_name"] = account
    if contact:
        kwargs["contact_name"] = contact
    if deal:
        kwargs["deal_name"] = deal

    from ..workflows import get_workflow_prompt
    prompt = get_workflow_prompt(name, **kwargs)

    console.print(f"[info]🚀 Running: {WORKFLOW_CATALOG[name]['emoji']} {WORKFLOW_CATALOG[name]['name']}[/info]")
    stream_response(assistant, prompt)


@app.command()
def workflows():
    """List all available workflows."""
    print_header()
    show_workflows()


def run():
    """Entry point for the CLI."""
    app()
