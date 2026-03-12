"""
Core Sales Assistant Agent.
Uses Claude claude-opus-4-6 with adaptive thinking and the full tool suite.
Implements a streaming agentic loop with all SaaS tool integrations.
"""

import asyncio
import json
from typing import AsyncIterator, Optional
from dataclasses import dataclass, field

import anthropic

from .tools.apollo import ApolloTools
from .tools.gong import GongTools
from .tools.granola import GranolaTools
from .tools.crm import CRMTools
from .tools.email_tools import EmailTools
from .tools.research import ResearchTools
from .prompts.system import get_system_prompt


MODEL = "claude-opus-4-6"
MAX_TOKENS = 8192
MAX_ITERATIONS = 20


@dataclass
class AgentEvent:
    """Events emitted by the agent during execution."""
    type: str  # "text", "thinking", "tool_call", "tool_result", "error", "done"
    content: str = ""
    tool_name: Optional[str] = None
    tool_input: Optional[dict] = None
    metadata: dict = field(default_factory=dict)


class SalesAssistant:
    """
    AI Sales Assistant powered by Claude claude-opus-4-6.

    Integrates with Apollo.io, Gong, Granola, CRM, and email tools
    to automate and accelerate B2B technology sales.
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        apollo_api_key: Optional[str] = None,
        gong_access_key: Optional[str] = None,
        gong_secret: Optional[str] = None,
        granola_api_key: Optional[str] = None,
        enable_thinking: bool = True,
    ):
        self.client = anthropic.AsyncAnthropic(api_key=api_key)
        self.enable_thinking = enable_thinking

        # Initialize tool integrations
        self.apollo = ApolloTools(api_key=apollo_api_key)
        self.gong = GongTools(access_key=gong_access_key, access_key_secret=gong_secret)
        self.granola = GranolaTools(api_key=granola_api_key)
        self.crm = CRMTools()
        self.email = EmailTools()
        self.research = ResearchTools()

        # Build unified tool registry
        self._tools: dict[str, object] = {}  # tool_name -> tool handler instance
        self._tool_definitions: list[dict] = []
        self._build_tool_registry()

        # Conversation history
        self.messages: list[dict] = []

    def _build_tool_registry(self):
        """Build the unified tool registry from all integrations."""
        integrations = [
            self.apollo,
            self.gong,
            self.granola,
            self.crm,
            self.email,
            self.research,
        ]
        for integration in integrations:
            for tool_def in integration.get_tool_definitions():
                tool_name = tool_def["name"]
                self._tools[tool_name] = integration
                self._tool_definitions.append(tool_def)

    def reset_conversation(self):
        """Clear conversation history for a new session."""
        self.messages = []

    async def _execute_tool(self, tool_name: str, tool_input: dict) -> str:
        """Execute a tool by dispatching to the appropriate integration."""
        handler = self._tools.get(tool_name)
        if not handler:
            return json.dumps({"error": f"Unknown tool: {tool_name}"})

        try:
            return await handler.execute_tool(tool_name, tool_input)
        except Exception as e:
            return json.dumps({"error": f"Tool execution failed: {str(e)}", "tool": tool_name})

    async def chat(self, user_message: str) -> AsyncIterator[AgentEvent]:
        """
        Send a message and stream the agent's response.
        Handles the full agentic loop with tool use.
        """
        self.messages.append({"role": "user", "content": user_message})

        iteration = 0
        while iteration < MAX_ITERATIONS:
            iteration += 1

            # Build request params
            params = {
                "model": MODEL,
                "max_tokens": MAX_TOKENS,
                "system": get_system_prompt(),
                "tools": self._tool_definitions,
                "messages": self.messages,
            }

            if self.enable_thinking:
                params["thinking"] = {"type": "adaptive"}

            try:
                async with self.client.messages.stream(**params) as stream:
                    # Collect full response for history
                    current_thinking = ""
                    current_text = ""
                    current_tool_uses = []
                    content_blocks = []

                    async for event in stream:
                        if event.type == "content_block_start":
                            block = event.content_block
                            if block.type == "thinking":
                                current_thinking = ""
                            elif block.type == "text":
                                current_text = ""
                            elif block.type == "tool_use":
                                current_tool_uses.append({
                                    "id": block.id,
                                    "name": block.name,
                                    "input": {},
                                    "_input_json": "",
                                })

                        elif event.type == "content_block_delta":
                            delta = event.delta
                            if delta.type == "thinking_delta":
                                current_thinking += delta.thinking
                                yield AgentEvent(type="thinking", content=delta.thinking)
                            elif delta.type == "text_delta":
                                current_text += delta.text
                                yield AgentEvent(type="text", content=delta.text)
                            elif delta.type == "input_json_delta":
                                if current_tool_uses:
                                    current_tool_uses[-1]["_input_json"] += delta.partial_json

                        elif event.type == "content_block_stop":
                            # Parse completed tool input JSON
                            if current_tool_uses and current_tool_uses[-1].get("_input_json"):
                                try:
                                    current_tool_uses[-1]["input"] = json.loads(current_tool_uses[-1]["_input_json"])
                                except json.JSONDecodeError:
                                    pass
                                del current_tool_uses[-1]["_input_json"]

                    # Get final message for stop_reason and full content
                    final_message = await stream.get_final_message()

                    # Reconstruct content blocks for history
                    assistant_content = []
                    for block in final_message.content:
                        if block.type == "thinking":
                            assistant_content.append({"type": "thinking", "thinking": block.thinking, "signature": block.signature})
                        elif block.type == "text":
                            assistant_content.append({"type": "text", "text": block.text})
                        elif block.type == "tool_use":
                            assistant_content.append({"type": "tool_use", "id": block.id, "name": block.name, "input": block.input})

                    self.messages.append({"role": "assistant", "content": assistant_content})

                    # If no tool calls, we're done
                    if final_message.stop_reason == "end_turn":
                        yield AgentEvent(type="done", metadata={"stop_reason": "end_turn", "iterations": iteration})
                        return

                    # Execute tool calls
                    tool_result_content = []
                    tool_use_blocks = [b for b in final_message.content if b.type == "tool_use"]

                    for tool_use in tool_use_blocks:
                        yield AgentEvent(
                            type="tool_call",
                            tool_name=tool_use.name,
                            tool_input=tool_use.input,
                            content=f"Calling {tool_use.name}...",
                        )

                        result = await self._execute_tool(tool_use.name, tool_use.input)

                        yield AgentEvent(
                            type="tool_result",
                            tool_name=tool_use.name,
                            content=result[:500] + "..." if len(result) > 500 else result,
                        )

                        tool_result_content.append({
                            "type": "tool_result",
                            "tool_use_id": tool_use.id,
                            "content": result,
                        })

                    self.messages.append({"role": "user", "content": tool_result_content})

            except anthropic.APIError as e:
                yield AgentEvent(type="error", content=f"API error: {str(e)}")
                return
            except Exception as e:
                yield AgentEvent(type="error", content=f"Unexpected error: {str(e)}")
                return

        yield AgentEvent(type="done", metadata={"stop_reason": "max_iterations", "iterations": iteration})

    async def quick_task(self, task: str, context: Optional[dict] = None) -> str:
        """
        Execute a quick task without streaming.
        Returns the final text response.
        """
        if context:
            prompt = f"{task}\n\nContext:\n{json.dumps(context, indent=2)}"
        else:
            prompt = task

        full_response = ""
        async for event in self.chat(prompt):
            if event.type == "text":
                full_response += event.content
        return full_response

    # ─── High-Level Workflows ──────────────────────────────────────────────────

    async def daily_briefing(self) -> AsyncIterator[AgentEvent]:
        """Generate a comprehensive daily sales briefing."""
        from .prompts.system import get_task_prompt
        prompt = get_task_prompt("daily_briefing")
        async for event in self.chat(prompt):
            yield event

    async def deal_review(self, deal_id: Optional[str] = None) -> AsyncIterator[AgentEvent]:
        """Run a deal review — either for a specific deal or the full pipeline."""
        from .prompts.system import get_task_prompt
        if deal_id:
            prompt = f"Run a thorough deal review for deal ID: {deal_id}. Pull all available data from Gong, CRM, and Granola. Assess health, risks, and recommended actions."
        else:
            prompt = get_task_prompt("deal_review")
        async for event in self.chat(prompt):
            yield event

    async def meeting_prep(self, company: str, meeting_type: str = "discovery", attendees: Optional[list[str]] = None) -> AsyncIterator[AgentEvent]:
        """Prepare for an upcoming meeting."""
        attendees_str = f"\nAttendees: {', '.join(attendees)}" if attendees else ""
        prompt = f"""Help me prepare for a {meeting_type} meeting with {company}.{attendees_str}

Please:
1. Research the company (news, LinkedIn signals, tech stack)
2. Enrich key attendee contacts if provided
3. Review any prior meeting notes from Granola
4. Check our CRM for deal history
5. Look up any Gong call history

Deliver:
- Meeting brief with key talking points
- 5 tailored discovery questions
- Anticipated objections and responses
- Recommended next steps to propose"""

        async for event in self.chat(prompt):
            yield event

    async def post_call_workflow(self, call_id: Optional[str] = None, deal_id: Optional[str] = None, meeting_notes: Optional[str] = None) -> AsyncIterator[AgentEvent]:
        """Automate post-call tasks: summarize, update CRM, draft follow-up."""
        parts = ["Help me complete my post-call workflow efficiently."]

        if call_id:
            parts.append(f"Gong call ID: {call_id} — pull transcript and insights.")
        if deal_id:
            parts.append(f"CRM deal ID: {deal_id} — I'll want you to update it.")
        if meeting_notes:
            parts.append(f"My meeting notes:\n{meeting_notes}")

        parts.append("""
Please:
1. Pull and analyze the call data
2. Extract key findings (pain, budget, timeline, authority, competition)
3. Update the CRM deal with stage, next steps, and a call note
4. Draft a follow-up email for my approval
5. Create a follow-up task in the CRM
""")
        prompt = "\n".join(parts)
        async for event in self.chat(prompt):
            yield event

    async def write_follow_up_email(self, contact: str, company: str, context: str, objective: str) -> AsyncIterator[AgentEvent]:
        """Draft a personalized follow-up email."""
        prompt = f"""Write a personalized follow-up email for:
- Contact: {contact} at {company}
- Context: {context}
- Goal of this email: {objective}

First get the email history with this contact if possible, then draft a compelling email.
Show me the draft and wait for my approval before sending."""

        async for event in self.chat(prompt):
            yield event

    async def pipeline_forecast(self, owner_email: Optional[str] = None) -> AsyncIterator[AgentEvent]:
        """Run a pipeline forecast analysis."""
        from .prompts.system import get_task_prompt
        prompt = get_task_prompt("pipeline_forecast")
        if owner_email:
            prompt += f"\n\nFocus on deals owned by: {owner_email}"
        async for event in self.chat(prompt):
            yield event

    async def enrich_prospect(self, company: str, contact_email: Optional[str] = None, contact_name: Optional[str] = None, domain: Optional[str] = None) -> AsyncIterator[AgentEvent]:
        """Comprehensive prospect research using Apollo and other tools."""
        parts = [f"Do a comprehensive research briefing on {company}."]

        if contact_email or contact_name:
            name = contact_name or contact_email
            parts.append(f"Key contact to research: {name}")

        parts.append("""
Please:
1. Enrich the company (firmographics, tech stack, funding, headcount)
2. Get buyer intent signals
3. Search for relevant stakeholders (decision makers, technical evaluators)
4. Pull recent company news and triggers
5. Check LinkedIn hiring signals

Deliver a 1-page prospect brief I can use before outreach.""")

        async for event in self.chat("\n".join(parts)):
            yield event
