"""Web UI for the Sales Assistant — Flask + Server-Sent Events for streaming."""
import json
import uuid
from flask import Flask, Response, request, jsonify, send_from_directory
from ..assistant import SalesAssistant
from ..config import config
from ..workflows import WORKFLOW_CATALOG
from ..tools.crm import CRMTool
from ..tools.gong import GongTool

app = Flask(__name__, static_folder="web_static")

# In-memory session store: session_id → SalesAssistant
_sessions: dict[str, SalesAssistant] = {}


def _get_session(session_id: str) -> SalesAssistant:
    if session_id not in _sessions:
        _sessions[session_id] = SalesAssistant()
    return _sessions[session_id]


# ── Static files ────────────────────────────────────────────────────────────

@app.route("/")
def index():
    return send_from_directory("web_static", "index.html")


# ── API ─────────────────────────────────────────────────────────────────────

@app.route("/api/session", methods=["POST"])
def create_session():
    session_id = str(uuid.uuid4())
    _get_session(session_id)  # eagerly create
    return jsonify({
        "session_id": session_id,
        "seller": {
            "name": config.seller.name,
            "title": config.seller.title,
            "company": config.seller.company,
        },
    })


@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json()
    session_id = data.get("session_id", "default")
    message = data.get("message", "")
    if not message:
        return jsonify({"error": "message is required"}), 400

    assistant = _get_session(session_id)

    def generate():
        try:
            for chunk in assistant.chat(message, stream=True):
                payload = json.dumps({"type": "text", "content": chunk})
                yield f"data: {payload}\n\n"
        except Exception as e:
            payload = json.dumps({"type": "error", "content": str(e)})
            yield f"data: {payload}\n\n"
        finally:
            yield "data: " + json.dumps({"type": "done"}) + "\n\n"

    return Response(generate(), mimetype="text/event-stream",
                    headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


@app.route("/api/workflow", methods=["POST"])
def run_workflow():
    data = request.get_json()
    session_id = data.get("session_id", "default")
    workflow_name = data.get("workflow")
    kwargs = {k: v for k, v in data.items()
              if k not in ("session_id", "workflow")}

    if not workflow_name:
        return jsonify({"error": "workflow is required"}), 400

    assistant = _get_session(session_id)

    def generate():
        try:
            for chunk in assistant.run_workflow(workflow_name, **kwargs):
                payload = json.dumps({"type": "text", "content": chunk})
                yield f"data: {payload}\n\n"
        except Exception as e:
            payload = json.dumps({"type": "error", "content": str(e)})
            yield f"data: {payload}\n\n"
        finally:
            yield "data: " + json.dumps({"type": "done"}) + "\n\n"

    return Response(generate(), mimetype="text/event-stream",
                    headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


@app.route("/api/clear", methods=["POST"])
def clear():
    data = request.get_json()
    session_id = data.get("session_id", "default")
    if session_id in _sessions:
        _sessions[session_id].reset_conversation()
    return jsonify({"ok": True})


@app.route("/api/workflows", methods=["GET"])
def get_workflows():
    workflows = [
        {"id": k, "name": v["name"], "description": v["description"], "emoji": v["emoji"]}
        for k, v in WORKFLOW_CATALOG.items()
    ]
    return jsonify({"workflows": workflows})


@app.route("/api/data/pipeline", methods=["GET"])
def get_pipeline_data():
    """Return chart-ready pipeline and forecast data."""
    crm = CRMTool()
    pipeline = crm.get_pipeline()

    # Aggregate by stage
    stage_totals: dict[str, float] = {}
    for opp in pipeline["opportunities"]:
        stage = opp["stage"].split(" /")[0].split(" —")[0].strip()
        stage_totals[stage] = stage_totals.get(stage, 0) + opp["amount"]

    # Forecast breakdown
    quota = pipeline["quota"]
    closed = pipeline["closed_won_qtd"]
    commit = pipeline["commit"]
    best_case = pipeline["best_case"]

    # Team performance from Gong
    try:
        gong = GongTool()
        team = gong.get_team_performance()
        reps = [
            {"name": r["name"].split()[0], "win_rate": r["win_rate"], "pipeline": r["pipeline_created"]}
            for r in team.get("reps", [])
        ]
    except Exception:
        reps = []

    return jsonify({
        "pipeline_by_stage": [
            {"stage": stage, "amount": round(amount)}
            for stage, amount in stage_totals.items()
        ],
        "forecast": {
            "quota": quota,
            "closed_won": closed,
            "commit": commit,
            "best_case": best_case,
            "attainment_pct": round(pipeline["quota_attainment_qtd"], 1),
        },
        "team": reps,
        "summary": {
            "total_pipeline": pipeline["total_pipeline"],
            "weighted_pipeline": pipeline["weighted_pipeline"],
            "days_left": pipeline["days_left_in_quarter"],
            "coverage_ratio": pipeline["pipeline_coverage_ratio"],
        },
    })


def run(host="127.0.0.1", port=5000, debug=False):
    print(f"\n  Sales Assistant Web UI")
    print(f"  Open your browser → http://{host}:{port}\n")
    app.run(host=host, port=port, debug=debug, threaded=True)
