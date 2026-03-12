"""Core Sales Assistant — Claude-powered AI agent with SaaS tool integrations.

Uses Claude Opus 4.6 with adaptive thinking and streaming.
Handles agentic loops with full tool use against Apollo, Gong, Granola, CRM, and Email.
"""
import json
from typing import Iterator
import anthropic
from .config import config
from .tools.registry import build_tool_registry, execute_tool, get_all_tool_definitions


SYSTEM_PROMPT = """You are an elite AI sales assistant for {seller_name}, a {seller_title} at {seller_company}.

Your role is to help {seller_name} be the most effective technology seller possible by:

1. **Streamlining research** — Quickly surface relevant intelligence on prospects, accounts, and deals
2. **Automating repetitive tasks** — Meeting recaps, CRM updates, follow-up emails, action item tracking
3. **Accelerating deal velocity** — Identify risks, coach on next steps, flag at-risk deals
4. **Personalizing outreach** — Craft compelling, personalized emails and talking points
5. **Pipeline management** — Review deals against MEDDIC/BANT frameworks, forecast accuracy

## Tools Available
You have access to:
- **Apollo.io**: Search 275M+ contacts, enrich leads, manage email sequences
- **Gong**: Access call recordings, transcripts, AI insights, deal intelligence
- **Granola**: Retrieve meeting notes, action items, create post-meeting recaps
- **CRM** (Salesforce/HubSpot): Read/update deals, log activities, get pipeline & forecast
- **Email**: Draft and send personalized follow-ups, access templates
- **Research**: Company intelligence, news, LinkedIn signals, competitive intel

## Behavioral Guidelines
- Be proactive — don't just answer questions, anticipate what the seller needs
- When reviewing deals, always apply MEDDIC lens (Metrics, Economic Buyer, Decision Criteria, Decision Process, Identify Pain, Champion)
- Draft emails that are concise, valuable, and action-oriented — never fluffy
- Flag risks clearly and suggest concrete next steps
- Quantify impact wherever possible (time saved, revenue risk, deal acceleration)
- When you draft an email, write the FULL email text — not a template with placeholders
- Before sending anything, summarize what you're about to do and confirm

## Communication Style
- Be direct and efficient — the seller is busy
- Use bullet points for lists of action items or findings
- Lead with the most important information
- Use bold for critical findings or risks

Today's date: {today}
Seller: {seller_name} | {seller_title} | {seller_company} | {seller_email}
"""


class SalesAssistant:
    """The core AI sales assistant powered by Claude Opus 4.6."""

    def __init__(self):
        if not config.anthropic_api_key:
            raise ValueError("ANTHROPIC_API_KEY is not set. Please set it in your .env file.")

        self.client = anthropic.Anthropic(api_key=config.anthropic_api_key)
        self.tool_registry = build_tool_registry()
        self.tool_definitions = get_all_tool_definitions()
        self.conversation_history: list[dict] = []
        self.seller = config.seller

    def _get_system_prompt(self) -> str:
        from datetime import date
        return SYSTEM_PROMPT.format(
            seller_name=self.seller.name,
            seller_title=self.seller.title,
            seller_company=self.seller.company,
            seller_email=self.seller.email or "not set",
            today=date.today().isoformat(),
        )

    def chat(
        self,
        user_message: str,
        stream: bool = True,
    ) -> Iterator[str] | str:
        """
        Send a message and get a response, using streaming by default.
        Handles the full agentic loop (tool calls → results → final response).

        Yields text chunks if stream=True, returns full string if stream=False.
        """
        self.conversation_history.append({"role": "user", "content": user_message})

        if stream:
            return self._stream_response()
        else:
            return self._get_response()

    def _stream_response(self) -> Iterator[str]:
        """Stream the response, handling tool calls in the agentic loop."""
        while True:
            tool_calls_made = []
            response_text = []

            with self.client.messages.stream(
                model=config.model,
                max_tokens=8192,
                system=self._get_system_prompt(),
                thinking={"type": "adaptive"},
                tools=self.tool_definitions,
                messages=self.conversation_history,
            ) as stream:
                for event in stream:
                    if event.type == "content_block_delta":
                        if event.delta.type == "text_delta":
                            text = event.delta.text
                            response_text.append(text)
                            yield text

                final_message = stream.get_final_message()

            # Collect tool use blocks
            tool_use_blocks = [
                block for block in final_message.content
                if block.type == "tool_use"
            ]

            # Append assistant response to history
            self.conversation_history.append({
                "role": "assistant",
                "content": final_message.content,
            })

            if final_message.stop_reason != "tool_use" or not tool_use_blocks:
                break

            # Execute tools and collect results
            tool_results = []
            for tool_block in tool_use_blocks:
                yield f"\n\n⚙️ *[Using {tool_block.name}...]*\n"

                result_json = execute_tool(
                    tool_block.name,
                    tool_block.input,
                    self.tool_registry,
                )
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": tool_block.id,
                    "content": result_json,
                })

            self.conversation_history.append({
                "role": "user",
                "content": tool_results,
            })

    def _get_response(self) -> str:
        """Non-streaming response with full agentic loop."""
        full_text = []
        for chunk in self._stream_response():
            full_text.append(chunk)
        return "".join(full_text)

    def reset_conversation(self):
        """Clear conversation history to start fresh."""
        self.conversation_history = []

    def run_workflow(self, workflow_name: str, **kwargs) -> Iterator[str]:
        """Run a predefined workflow as a structured prompt."""
        from .workflows import get_workflow_prompt
        prompt = get_workflow_prompt(workflow_name, **kwargs)
        return self.chat(prompt)

    def get_conversation_summary(self) -> str:
        """Get a summary of the current conversation for handoff or logging."""
        if not self.conversation_history:
            return "No conversation history."

        messages_for_summary = [
            msg for msg in self.conversation_history
            if isinstance(msg.get("content"), str) or (
                isinstance(msg.get("content"), list) and
                any(b.get("type") == "text" for b in msg["content"] if isinstance(b, dict))
            )
        ]

        if len(messages_for_summary) < 2:
            return "Conversation too short to summarize."

        # Use a quick, non-streaming call for the summary
        response = self.client.messages.create(
            model="claude-haiku-4-5",
            max_tokens=512,
            messages=[
                {
                    "role": "user",
                    "content": f"Summarize this sales assistant conversation in 3-5 bullet points, focusing on decisions made and actions to take:\n\n{json.dumps(self.conversation_history[-10:], default=str)}",
                }
            ],
        )
        return next((b.text for b in response.content if b.type == "text"), "")
