"""
CLI interface for the Sales Assistant.
Provides a rich terminal UI with workflow shortcuts and interactive chat.
"""

import asyncio
from typing import Optional
import typer
from rich.console import Console
from rich.prompt import Prompt, Confirm
from rich.panel import Panel
from rich.table import Table
from rich import box

from .agent import SalesAssistant
from .utils.display import print_event_stream, print_banner, print_section, console
from .utils.config import load_config

app = typer.Typer(
    name="sales-assistant",
    help="AI-powered sales assistant integrating Apollo.io, Gong, Granola, and your CRM",
    rich_markup_mode="rich",
)


def get_assistant() -> SalesAssistant:
    """Create a configured SalesAssistant from environment variables."""
    config = load_config()
    return SalesAssistant(
        api_key=config.get("anthropic_api_key"),
        apollo_api_key=config.get("apollo_api_key"),
        gong_access_key=config.get("gong_access_key"),
        gong_secret=config.get("gong_secret"),
        granola_api_key=config.get("granola_api_key"),
    )


@app.command()
def chat(
    show_thinking: bool = typer.Option(False, "--thinking", "-t", help="Show Claude's reasoning process"),
    session: bool = typer.Option(True, help="Maintain conversation history across messages"),
):
    """
    [bold cyan]Interactive chat[/bold cyan] — Ask the assistant anything.

    Examples:
    - "What should I focus on today?"
    - "Help me prep for my Acme Corp call"
    - "Review my pipeline and flag at-risk deals"
    - "Write a follow-up email for John at TechCorp"
    """
    print_banner()
    assistant = get_assistant()

    console.print("[dim]Type your question or use a quick command:[/dim]")
    console.print("[dim]/brief = Daily briefing | /review = Deal review | /forecast = Pipeline forecast | /quit = Exit[/dim]\n")

    while True:
        try:
            user_input = Prompt.ask("[bold cyan]You[/bold cyan]").strip()
        except (KeyboardInterrupt, EOFError):
            console.print("\n[dim]Goodbye![/dim]")
            break

        if not user_input:
            continue

        if user_input.lower() in ("/quit", "/exit", "/q"):
            console.print("[dim]Goodbye![/dim]")
            break

        # Handle slash commands
        if user_input.startswith("/"):
            user_input = _handle_slash_command(user_input, assistant)
            if user_input is None:
                continue

        if not session:
            assistant.reset_conversation()

        console.print(f"\n[bold green]Assistant[/bold green]")
        asyncio.run(_stream_response(assistant, user_input, show_thinking))
        console.print()


@app.command()
def brief(
    show_thinking: bool = typer.Option(False, "--thinking", "-t"),
):
    """
    [bold]Daily briefing[/bold] — Get your morning sales brief:
    action items, pipeline health, and top priorities for the day.
    """
    print_banner()
    assistant = get_assistant()
    print_section("Daily Sales Briefing")
    asyncio.run(_run_workflow(assistant.daily_briefing(), show_thinking))


@app.command()
def review(
    deal_id: Optional[str] = typer.Argument(None, help="Specific deal ID to review (or omit for full pipeline)"),
    show_thinking: bool = typer.Option(False, "--thinking", "-t"),
):
    """
    [bold]Deal review[/bold] — AI-powered deal analysis with Gong insights,
    health scoring, risk flags, and recommended actions.
    """
    print_banner()
    assistant = get_assistant()
    print_section(f"Deal Review{f': {deal_id}' if deal_id else ' — Full Pipeline'}")
    asyncio.run(_run_workflow(assistant.deal_review(deal_id=deal_id), show_thinking))


@app.command()
def prep(
    company: str = typer.Argument(..., help="Company name to prepare for"),
    meeting_type: str = typer.Option("discovery", "--type", "-t", help="Meeting type: discovery, demo, follow_up, negotiation, qbr"),
    attendees: Optional[str] = typer.Option(None, "--attendees", "-a", help="Comma-separated attendee names or emails"),
    show_thinking: bool = typer.Option(False, "--thinking"),
):
    """
    [bold]Meeting prep[/bold] — Get a complete meeting brief:
    company research, contact enrichment, prior notes, and tailored questions.
    """
    print_banner()
    assistant = get_assistant()
    attendee_list = [a.strip() for a in attendees.split(",")] if attendees else None
    print_section(f"Meeting Prep: {company} ({meeting_type})")
    asyncio.run(_run_workflow(
        assistant.meeting_prep(company=company, meeting_type=meeting_type, attendees=attendee_list),
        show_thinking,
    ))


@app.command()
def followup(
    contact: str = typer.Argument(..., help="Contact name"),
    company: str = typer.Argument(..., help="Company name"),
    context: str = typer.Argument(..., help="What was discussed / reason for follow-up"),
    objective: str = typer.Option("Schedule next meeting", "--goal", "-g", help="What you want the email to achieve"),
    show_thinking: bool = typer.Option(False, "--thinking"),
):
    """
    [bold]Follow-up email[/bold] — Draft a personalized, context-aware follow-up email.
    Shows draft for approval before sending.
    """
    print_banner()
    assistant = get_assistant()
    print_section(f"Follow-up Email: {contact} @ {company}")
    asyncio.run(_run_workflow(
        assistant.write_follow_up_email(contact=contact, company=company, context=context, objective=objective),
        show_thinking,
    ))


@app.command()
def prospect(
    company: str = typer.Argument(..., help="Company name to research"),
    domain: Optional[str] = typer.Option(None, "--domain", "-d", help="Company domain (e.g., acme.com)"),
    contact: Optional[str] = typer.Option(None, "--contact", "-c", help="Key contact email or name"),
    show_thinking: bool = typer.Option(False, "--thinking"),
):
    """
    [bold]Prospect research[/bold] — Full company brief:
    firmographics, tech stack, intent signals, stakeholder map, and news triggers.
    """
    print_banner()
    assistant = get_assistant()
    print_section(f"Prospect Research: {company}")
    asyncio.run(_run_workflow(
        assistant.enrich_prospect(company=company, domain=domain, contact_email=contact),
        show_thinking,
    ))


@app.command()
def forecast(
    owner: Optional[str] = typer.Option(None, "--owner", "-o", help="Rep email to filter by"),
    show_thinking: bool = typer.Option(False, "--thinking"),
):
    """
    [bold]Pipeline forecast[/bold] — AI-powered forecast with deal momentum analysis,
    probability adjustments, and commit/upside/at-risk categorization.
    """
    print_banner()
    assistant = get_assistant()
    print_section("Pipeline Forecast")
    asyncio.run(_run_workflow(assistant.pipeline_forecast(owner_email=owner), show_thinking))


@app.command()
def postcall(
    call_id: Optional[str] = typer.Option(None, "--call", "-c", help="Gong call ID"),
    deal_id: Optional[str] = typer.Option(None, "--deal", "-d", help="CRM deal ID"),
    notes: Optional[str] = typer.Option(None, "--notes", "-n", help="Your meeting notes"),
    show_thinking: bool = typer.Option(False, "--thinking"),
):
    """
    [bold]Post-call workflow[/bold] — Automates everything after a call:
    pull Gong insights, update CRM, draft follow-up email, create tasks.
    """
    print_banner()
    assistant = get_assistant()
    print_section("Post-Call Workflow")
    asyncio.run(_run_workflow(
        assistant.post_call_workflow(call_id=call_id, deal_id=deal_id, meeting_notes=notes),
        show_thinking,
    ))


@app.command()
def tools():
    """List all available tool integrations and their status."""
    print_banner()
    config = load_config()

    table = Table(title="Tool Integrations", box=box.ROUNDED, border_style="cyan")
    table.add_column("Tool", style="bold")
    table.add_column("Status", justify="center")
    table.add_column("Capabilities")

    integrations = [
        ("Apollo.io", bool(config.get("apollo_api_key")), "Contact enrichment, company data, intent signals, sequences"),
        ("Gong.io", bool(config.get("gong_access_key")), "Call analysis, transcripts, deal intelligence, rep performance"),
        ("Granola", bool(config.get("granola_api_key")), "Meeting notes, action items, note search"),
        ("HubSpot CRM", bool(config.get("hubspot_api_key")), "Pipeline management, deal updates, activity logging"),
        ("Gmail", bool(config.get("sender_email")), "Send emails, draft follow-ups, email history"),
        ("Research", True, "Company news, LinkedIn insights, trigger events"),
        ("Claude claude-opus-4-6", bool(config.get("anthropic_api_key")), "AI reasoning, strategy, writing, analysis"),
    ]

    for name, configured, capabilities in integrations:
        status = "[green]✓ Connected[/green]" if configured else "[yellow]○ Mock Mode[/yellow]"
        table.add_row(name, status, capabilities)

    console.print(table)
    console.print("\n[dim]Set API keys in .env to connect real integrations. Mock mode uses realistic sample data.[/dim]")


# ─── Helpers ──────────────────────────────────────────────────────────────────

def _handle_slash_command(command: str, assistant: SalesAssistant) -> Optional[str]:
    """Convert slash commands to natural language prompts."""
    mapping = {
        "/brief": "Generate my daily sales briefing — recent meetings, open action items, pipeline health, and top 3 priorities for today.",
        "/review": "Run a full pipeline deal review — analyze each deal's health, momentum, and flag risks.",
        "/forecast": "Run a pipeline forecast analysis — categorize deals into committed, upside, and at-risk.",
        "/help": None,  # Handled below
    }

    if command in mapping:
        if command == "/help":
            console.print(Panel(
                "[bold]Available Commands:[/bold]\n"
                "/brief    → Daily sales briefing\n"
                "/review   → Pipeline deal review\n"
                "/forecast → Pipeline forecast\n"
                "/help     → Show this help\n"
                "/quit     → Exit\n\n"
                "[bold]Or just ask anything in natural language![/bold]",
                title="Help",
                border_style="cyan",
            ))
            return None
        return mapping[command]

    # Unknown slash command — pass through as-is
    return command


async def _stream_response(assistant: SalesAssistant, prompt: str, show_thinking: bool = False):
    """Stream a single response."""
    await print_event_stream(assistant.chat(prompt), show_thinking=show_thinking)


async def _run_workflow(workflow, show_thinking: bool = False):
    """Run a named workflow and stream output."""
    await print_event_stream(workflow, show_thinking=show_thinking)


def main():
    """Entry point for the CLI."""
    app()


if __name__ == "__main__":
    main()
