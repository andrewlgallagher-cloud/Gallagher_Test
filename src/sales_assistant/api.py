"""
FastAPI web interface for the Sales Assistant.
Provides REST endpoints and Server-Sent Events for streaming responses.
"""

import json
import asyncio
from typing import Optional, AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.responses import StreamingResponse, HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from .agent import SalesAssistant
from .utils.config import load_config

# Global assistant instance
_assistant: Optional[SalesAssistant] = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global _assistant
    config = load_config()
    _assistant = SalesAssistant(
        api_key=config.get("anthropic_api_key"),
        apollo_api_key=config.get("apollo_api_key"),
        gong_access_key=config.get("gong_access_key"),
        gong_secret=config.get("gong_secret"),
        granola_api_key=config.get("granola_api_key"),
    )
    yield
    _assistant = None


app = FastAPI(
    title="Sales Assistant API",
    description="AI-powered B2B sales assistant with Apollo.io, Gong, Granola, and CRM integration",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ─── Request Models ────────────────────────────────────────────────────────────

class ChatRequest(BaseModel):
    message: str
    reset_history: bool = False


class MeetingPrepRequest(BaseModel):
    company: str
    meeting_type: str = "discovery"
    attendees: list[str] = []


class FollowUpRequest(BaseModel):
    contact: str
    company: str
    context: str
    objective: str = "Schedule next meeting"


class ProspectRequest(BaseModel):
    company: str
    domain: Optional[str] = None
    contact_email: Optional[str] = None


class PostCallRequest(BaseModel):
    call_id: Optional[str] = None
    deal_id: Optional[str] = None
    meeting_notes: Optional[str] = None


# ─── SSE Streaming Helper ──────────────────────────────────────────────────────

async def event_stream_generator(workflow) -> AsyncIterator[str]:
    """Convert agent events to SSE format."""
    async for event in workflow:
        data = {
            "type": event.type,
            "content": event.content,
        }
        if event.tool_name:
            data["tool_name"] = event.tool_name
        if event.tool_input:
            data["tool_input"] = event.tool_input
        if event.metadata:
            data["metadata"] = event.metadata

        yield f"data: {json.dumps(data)}\n\n"

    yield "data: {\"type\": \"stream_end\"}\n\n"


# ─── Endpoints ─────────────────────────────────────────────────────────────────

@app.get("/", response_class=HTMLResponse)
async def root():
    """Serve a simple web UI for the sales assistant."""
    return HTMLResponse(content=get_web_ui(), status_code=200)


@app.get("/health")
async def health():
    return {"status": "healthy", "assistant": _assistant is not None}


@app.get("/tools")
async def list_tools():
    """List all available tools and their integration status."""
    config = load_config()
    return {
        "integrations": [
            {"name": "Apollo.io", "connected": bool(config.get("apollo_api_key")), "capabilities": ["contact_enrichment", "company_enrichment", "intent_signals", "contact_search"]},
            {"name": "Gong.io", "connected": bool(config.get("gong_access_key")), "capabilities": ["call_analysis", "transcripts", "deal_insights", "rep_performance"]},
            {"name": "Granola", "connected": bool(config.get("granola_api_key")), "capabilities": ["meeting_notes", "action_items", "note_search"]},
            {"name": "CRM", "connected": bool(config.get("hubspot_api_key")), "capabilities": ["pipeline", "deal_updates", "activity_logging", "tasks"]},
            {"name": "Email", "connected": bool(config.get("sender_email")), "capabilities": ["send_email", "templates", "email_history"]},
        ]
    }


@app.post("/chat/stream")
async def chat_stream(request: ChatRequest):
    """
    Stream a chat response using Server-Sent Events.
    Each event is a JSON object with type, content, and optional tool info.
    """
    if not _assistant:
        raise HTTPException(status_code=503, detail="Assistant not initialized")

    if request.reset_history:
        _assistant.reset_conversation()

    return StreamingResponse(
        event_stream_generator(_assistant.chat(request.message)),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@app.post("/briefing/stream")
async def daily_briefing_stream():
    """Stream a daily sales briefing."""
    if not _assistant:
        raise HTTPException(status_code=503, detail="Assistant not initialized")

    _assistant.reset_conversation()
    return StreamingResponse(
        event_stream_generator(_assistant.daily_briefing()),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache"},
    )


@app.post("/deal-review/stream")
async def deal_review_stream(deal_id: Optional[str] = None):
    """Stream a deal review analysis."""
    if not _assistant:
        raise HTTPException(status_code=503, detail="Assistant not initialized")

    _assistant.reset_conversation()
    return StreamingResponse(
        event_stream_generator(_assistant.deal_review(deal_id=deal_id)),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache"},
    )


@app.post("/meeting-prep/stream")
async def meeting_prep_stream(request: MeetingPrepRequest):
    """Stream meeting preparation for a specific company."""
    if not _assistant:
        raise HTTPException(status_code=503, detail="Assistant not initialized")

    _assistant.reset_conversation()
    return StreamingResponse(
        event_stream_generator(_assistant.meeting_prep(
            company=request.company,
            meeting_type=request.meeting_type,
            attendees=request.attendees or None,
        )),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache"},
    )


@app.post("/follow-up/stream")
async def follow_up_stream(request: FollowUpRequest):
    """Stream a follow-up email draft."""
    if not _assistant:
        raise HTTPException(status_code=503, detail="Assistant not initialized")

    _assistant.reset_conversation()
    return StreamingResponse(
        event_stream_generator(_assistant.write_follow_up_email(
            contact=request.contact,
            company=request.company,
            context=request.context,
            objective=request.objective,
        )),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache"},
    )


@app.post("/prospect/stream")
async def prospect_stream(request: ProspectRequest):
    """Stream prospect research for a company."""
    if not _assistant:
        raise HTTPException(status_code=503, detail="Assistant not initialized")

    _assistant.reset_conversation()
    return StreamingResponse(
        event_stream_generator(_assistant.enrich_prospect(
            company=request.company,
            domain=request.domain,
            contact_email=request.contact_email,
        )),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache"},
    )


@app.post("/post-call/stream")
async def post_call_stream(request: PostCallRequest):
    """Stream post-call workflow automation."""
    if not _assistant:
        raise HTTPException(status_code=503, detail="Assistant not initialized")

    _assistant.reset_conversation()
    return StreamingResponse(
        event_stream_generator(_assistant.post_call_workflow(
            call_id=request.call_id,
            deal_id=request.deal_id,
            meeting_notes=request.meeting_notes,
        )),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache"},
    )


@app.post("/forecast/stream")
async def forecast_stream(owner_email: Optional[str] = None):
    """Stream a pipeline forecast analysis."""
    if not _assistant:
        raise HTTPException(status_code=503, detail="Assistant not initialized")

    _assistant.reset_conversation()
    return StreamingResponse(
        event_stream_generator(_assistant.pipeline_forecast(owner_email=owner_email)),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache"},
    )


# ─── Web UI ────────────────────────────────────────────────────────────────────

def get_web_ui() -> str:
    return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Sales Assistant</title>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; background: #0f1117; color: #e2e8f0; min-height: 100vh; }
  .header { background: #1a1f2e; border-bottom: 1px solid #2d3748; padding: 16px 24px; display: flex; align-items: center; gap: 12px; }
  .header h1 { font-size: 20px; font-weight: 700; color: #63b3ed; }
  .header .subtitle { font-size: 13px; color: #718096; }
  .container { max-width: 1200px; margin: 0 auto; padding: 24px; display: grid; grid-template-columns: 280px 1fr; gap: 24px; height: calc(100vh - 65px); }
  .sidebar { display: flex; flex-direction: column; gap: 8px; }
  .sidebar h3 { font-size: 11px; text-transform: uppercase; letter-spacing: 0.1em; color: #718096; margin-bottom: 4px; margin-top: 12px; }
  .btn { padding: 10px 14px; border-radius: 8px; border: none; cursor: pointer; font-size: 14px; font-weight: 500; text-align: left; transition: all 0.15s; width: 100%; }
  .btn-primary { background: #2b4c7e; color: #90cdf4; }
  .btn-primary:hover { background: #2c5282; }
  .btn-ghost { background: #1a1f2e; color: #a0aec0; border: 1px solid #2d3748; }
  .btn-ghost:hover { background: #2d3748; color: #e2e8f0; }
  .main { display: flex; flex-direction: column; background: #1a1f2e; border-radius: 12px; border: 1px solid #2d3748; overflow: hidden; }
  .messages { flex: 1; overflow-y: auto; padding: 24px; display: flex; flex-direction: column; gap: 16px; }
  .message { display: flex; gap: 12px; }
  .message.user { flex-direction: row-reverse; }
  .avatar { width: 32px; height: 32px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 14px; flex-shrink: 0; }
  .avatar.assistant { background: #2b4c7e; }
  .avatar.user { background: #2d3748; }
  .bubble { max-width: 80%; padding: 12px 16px; border-radius: 12px; font-size: 14px; line-height: 1.6; white-space: pre-wrap; }
  .bubble.assistant { background: #1e2535; border: 1px solid #2d3748; }
  .bubble.user { background: #2b4c7e; color: #e2e8f0; }
  .tool-call { font-size: 12px; color: #4299e1; background: #1a2740; padding: 4px 10px; border-radius: 20px; display: inline-block; margin: 4px 0; }
  .thinking { font-size: 12px; color: #718096; font-style: italic; }
  .input-area { padding: 16px; border-top: 1px solid #2d3748; display: flex; gap: 10px; }
  .input-field { flex: 1; background: #0f1117; border: 1px solid #2d3748; color: #e2e8f0; padding: 12px 16px; border-radius: 8px; font-size: 14px; resize: none; outline: none; }
  .input-field:focus { border-color: #4299e1; }
  .send-btn { background: #2b6cb0; color: white; border: none; padding: 12px 20px; border-radius: 8px; cursor: pointer; font-weight: 600; }
  .send-btn:hover { background: #2c5282; }
  .send-btn:disabled { opacity: 0.5; cursor: not-allowed; }
  .status-bar { padding: 8px 16px; background: #151922; border-top: 1px solid #2d3748; font-size: 12px; color: #4a5568; display: flex; gap: 16px; }
  .dot { width: 6px; height: 6px; border-radius: 50%; display: inline-block; margin-right: 4px; }
  .dot.green { background: #48bb78; }
  .dot.yellow { background: #ecc94b; }
  pre { background: #0f1117; padding: 12px; border-radius: 6px; overflow-x: auto; font-size: 12px; border: 1px solid #2d3748; white-space: pre-wrap; }
</style>
</head>
<body>
<div class="header">
  <div>
    <h1>⚡ Sales Assistant</h1>
    <div class="subtitle">Powered by Claude claude-opus-4-6 · Apollo · Gong · Granola · CRM</div>
  </div>
</div>
<div class="container">
  <div class="sidebar">
    <h3>Quick Actions</h3>
    <button class="btn btn-primary" onclick="runWorkflow('brief')">📋 Daily Briefing</button>
    <button class="btn btn-primary" onclick="runWorkflow('review')">💼 Deal Review</button>
    <button class="btn btn-primary" onclick="runWorkflow('forecast')">📈 Pipeline Forecast</button>
    <h3>Research & Prep</h3>
    <button class="btn btn-ghost" onclick="promptUser('Prep for meeting')">🎯 Meeting Prep</button>
    <button class="btn btn-ghost" onclick="promptUser('Research prospect')">🔍 Prospect Research</button>
    <button class="btn btn-ghost" onclick="promptUser('Write follow-up email')">📧 Follow-up Email</button>
    <h3>Post-Call</h3>
    <button class="btn btn-ghost" onclick="promptUser('Post-call workflow')">⚡ Post-Call Workflow</button>
    <button class="btn btn-ghost" onclick="promptUser('Update my CRM from our last call')">✏️ CRM Update</button>
    <h3>Examples</h3>
    <button class="btn btn-ghost" onclick="sendMessage('What are my open action items from this week?')">Action items this week</button>
    <button class="btn btn-ghost" onclick="sendMessage('Which deals haven\\'t had activity in 2 weeks?')">Stalled deals</button>
    <button class="btn btn-ghost" onclick="sendMessage('Help me research Acme Corp before my call tomorrow')">Research Acme Corp</button>
  </div>
  <div class="main">
    <div class="messages" id="messages">
      <div class="message">
        <div class="avatar assistant">🤖</div>
        <div class="bubble assistant">
Hi! I'm your AI sales assistant. I can help you with:

• **Daily briefings** — See your action items, pipeline health, and priorities
• **Deal reviews** — Get AI analysis of deal health and next best actions
• **Meeting prep** — Research companies and contacts before calls
• **Follow-up emails** — Draft personalized, context-aware follow-ups
• **Pipeline forecasting** — Understand which deals will close

I'm connected to Apollo.io, Gong, Granola, and your CRM. What would you like to work on?
        </div>
      </div>
    </div>
    <div class="input-area">
      <textarea class="input-field" id="userInput" rows="2" placeholder="Ask anything... e.g. 'What should I focus on today?' or 'Help me prep for my Acme Corp call'" onkeydown="handleKey(event)"></textarea>
      <button class="send-btn" id="sendBtn" onclick="sendFromInput()">Send</button>
    </div>
    <div class="status-bar" id="statusBar">
      <span><span class="dot green"></span>Claude claude-opus-4-6 Ready</span>
      <span id="toolStatus"></span>
    </div>
  </div>
</div>
<script>
let isStreaming = false;
let currentBubble = null;

function addMessage(role, content) {
  const messages = document.getElementById('messages');
  const div = document.createElement('div');
  div.className = `message ${role}`;
  const avatar = document.createElement('div');
  avatar.className = `avatar ${role}`;
  avatar.textContent = role === 'user' ? '👤' : '🤖';
  const bubble = document.createElement('div');
  bubble.className = `bubble ${role}`;
  bubble.textContent = content;
  div.appendChild(avatar);
  div.appendChild(bubble);
  messages.appendChild(div);
  messages.scrollTop = messages.scrollHeight;
  return bubble;
}

function addToolCall(toolName) {
  if (!currentBubble) return;
  const span = document.createElement('div');
  span.className = 'tool-call';
  span.textContent = `⚡ ${toolName}`;
  currentBubble.parentElement.appendChild(span);
  document.getElementById('messages').scrollTop = document.getElementById('messages').scrollHeight;
}

async function sendMessage(text) {
  if (isStreaming || !text.trim()) return;
  isStreaming = true;
  document.getElementById('sendBtn').disabled = true;
  document.getElementById('statusBar').innerHTML = '<span><span class="dot yellow"></span>Processing...</span>';

  addMessage('user', text);
  currentBubble = addMessage('assistant', '');
  currentBubble.textContent = '';

  try {
    const response = await fetch('/chat/stream', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({message: text})
    });

    const reader = response.body.getReader();
    const decoder = new TextDecoder();
    let buffer = '';

    while (true) {
      const {value, done} = await reader.read();
      if (done) break;
      buffer += decoder.decode(value, {stream: true});
      const lines = buffer.split('\\n');
      buffer = lines.pop();
      for (const line of lines) {
        if (line.startsWith('data: ')) {
          try {
            const event = JSON.parse(line.slice(6));
            if (event.type === 'text') {
              currentBubble.textContent += event.content;
              document.getElementById('messages').scrollTop = document.getElementById('messages').scrollHeight;
            } else if (event.type === 'tool_call') {
              addToolCall(event.tool_name);
              document.getElementById('toolStatus').textContent = `Using ${event.tool_name}...`;
            } else if (event.type === 'done' || event.type === 'stream_end') {
              document.getElementById('toolStatus').textContent = '';
            }
          } catch(e) {}
        }
      }
    }
  } catch(e) {
    if (currentBubble) currentBubble.textContent = 'Error: ' + e.message;
  }

  isStreaming = false;
  document.getElementById('sendBtn').disabled = false;
  document.getElementById('statusBar').innerHTML = '<span><span class="dot green"></span>Claude claude-opus-4-6 Ready</span>';
  currentBubble = null;
}

async function runWorkflow(type) {
  if (isStreaming) return;
  const endpoints = {
    brief: ['/briefing/stream', null],
    review: ['/deal-review/stream', null],
    forecast: ['/forecast/stream', null],
  };
  const [endpoint, body] = endpoints[type] || [null, null];
  if (!endpoint) return;

  isStreaming = true;
  document.getElementById('sendBtn').disabled = true;
  const labels = {brief: '📋 Daily Briefing', review: '💼 Deal Review', forecast: '📈 Pipeline Forecast'};
  addMessage('user', labels[type] || type);
  currentBubble = addMessage('assistant', '');

  try {
    const response = await fetch(endpoint, {method: 'POST', headers: {'Content-Type': 'application/json'}, body: body});
    const reader = response.body.getReader();
    const decoder = new TextDecoder();
    let buffer = '';
    while (true) {
      const {value, done} = await reader.read();
      if (done) break;
      buffer += decoder.decode(value, {stream: true});
      const lines = buffer.split('\\n');
      buffer = lines.pop();
      for (const line of lines) {
        if (line.startsWith('data: ')) {
          try {
            const event = JSON.parse(line.slice(6));
            if (event.type === 'text') {
              currentBubble.textContent += event.content;
              document.getElementById('messages').scrollTop = document.getElementById('messages').scrollHeight;
            } else if (event.type === 'tool_call') {
              addToolCall(event.tool_name);
            }
          } catch(e) {}
        }
      }
    }
  } catch(e) {
    if (currentBubble) currentBubble.textContent = 'Error: ' + e.message;
  }
  isStreaming = false;
  document.getElementById('sendBtn').disabled = false;
  currentBubble = null;
}

function promptUser(placeholder) {
  document.getElementById('userInput').value = placeholder + ': ';
  document.getElementById('userInput').focus();
}

function sendFromInput() {
  const input = document.getElementById('userInput');
  const text = input.value.trim();
  if (text) {
    input.value = '';
    sendMessage(text);
  }
}

function handleKey(e) {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault();
    sendFromInput();
  }
}
</script>
</body>
</html>"""
