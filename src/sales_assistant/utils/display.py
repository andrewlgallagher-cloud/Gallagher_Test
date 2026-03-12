"""
Rich-based display utilities for the CLI interface.
"""

from typing import AsyncIterator
from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown
from rich.syntax import Syntax
from rich.table import Table
from rich import box
from rich.live import Live
from rich.spinner import Spinner
import json

from ..agent import AgentEvent

console = Console()


def print_banner():
    """Print the sales assistant banner."""
    banner = """[bold cyan]
  ___       _        _             _     _         _
 / __| __ _| |___ __| |  /\  _____(_)___| |_ __ _ _ _| |_
 \__ \/ _` | / -_|_-< | / _ (_-<_-< (_-<  _/ _` | ' \  _|
 |___/\__,_|_\___/__/_|/_/ \_/__/__/_/__/\__\__,_|_||_\__|
                                                            [/bold cyan]
[dim]AI-Powered B2B Sales Assistant | Apollo · Gong · Granola · CRM[/dim]"""
    console.print(Panel(banner, border_style="cyan", padding=(0, 2)))
    console.print()


def print_section(title: str, style: str = "bold blue"):
    """Print a section header."""
    console.print(f"\n[{style}]{'─' * 3} {title} {'─' * (60 - len(title))}[/{style}]")


def format_tool_call(tool_name: str, tool_input: dict) -> str:
    """Format a tool call for display."""
    tool_display = {
        "apollo_enrich_contact": "🔍 Apollo: Enriching contact",
        "apollo_enrich_company": "🏢 Apollo: Enriching company",
        "apollo_search_contacts": "👥 Apollo: Searching contacts",
        "apollo_get_intent_data": "📊 Apollo: Getting intent signals",
        "gong_get_calls": "📞 Gong: Fetching recent calls",
        "gong_get_call_transcript": "📝 Gong: Getting call transcript",
        "gong_get_call_insights": "💡 Gong: Getting call insights",
        "gong_get_deal_insights": "📈 Gong: Getting deal intelligence",
        "gong_get_rep_performance": "🏆 Gong: Analyzing rep performance",
        "granola_get_recent_meetings": "📅 Granola: Loading recent meetings",
        "granola_get_meeting_notes": "🗒️ Granola: Getting meeting notes",
        "granola_get_action_items": "✅ Granola: Extracting action items",
        "granola_search_notes": "🔎 Granola: Searching notes",
        "crm_get_pipeline": "💼 CRM: Loading pipeline",
        "crm_update_deal": "✏️ CRM: Updating deal",
        "crm_log_activity": "📋 CRM: Logging activity",
        "crm_create_task": "⏰ CRM: Creating task",
        "email_send": "📧 Email: Sending",
        "email_get_templates": "📄 Email: Loading templates",
        "email_get_history": "📬 Email: Checking history",
        "research_company_news": "📰 Research: Company news",
        "research_linkedin_insights": "💼 Research: LinkedIn insights",
    }

    display_name = tool_display.get(tool_name, f"🔧 Tool: {tool_name}")

    # Show key input params
    key_params = []
    for key in ["company", "company_name", "domain", "email", "call_id", "deal_id", "contact_email", "query"]:
        if key in tool_input:
            key_params.append(f"{key}={tool_input[key]!r}")

    param_str = f" ({', '.join(key_params[:2])})" if key_params else ""
    return f"{display_name}{param_str}"


async def print_event_stream(event_iterator: AsyncIterator[AgentEvent], show_thinking: bool = False):
    """
    Stream and display agent events with rich formatting.
    """
    text_buffer = ""
    in_text_mode = False

    async for event in event_iterator:
        if event.type == "thinking" and show_thinking:
            if not in_text_mode:
                console.print("[dim italic]💭 Thinking...[/dim italic]", end="")
            console.print(f"[dim]{event.content}[/dim]", end="")

        elif event.type == "text":
            if not in_text_mode:
                console.print()
                in_text_mode = True
            text_buffer += event.content
            console.print(event.content, end="")

        elif event.type == "tool_call":
            if in_text_mode and text_buffer:
                console.print()
                text_buffer = ""
                in_text_mode = False
            tool_display = format_tool_call(event.tool_name, event.tool_input or {})
            console.print(f"\n[dim cyan]  {tool_display}[/dim cyan]", end="")

        elif event.type == "tool_result":
            console.print(f" [dim green]✓[/dim green]")

        elif event.type == "error":
            console.print(f"\n[bold red]Error: {event.content}[/bold red]")

        elif event.type == "done":
            if in_text_mode:
                console.print()
            metadata = event.metadata
            if metadata.get("iterations", 0) > 1:
                console.print(f"\n[dim]Completed in {metadata.get('iterations', 1)} iterations[/dim]")
