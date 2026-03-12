#!/usr/bin/env python3
"""
Sales Assistant — main entry point.

Usage:
  python main.py                    # Start web UI
  python main.py chat               # Interactive CLI chat
  python main.py brief              # Daily briefing
  python main.py review             # Deal review
  python main.py prep "Acme Corp"   # Meeting prep
  python main.py prospect "Acme"    # Prospect research
  python main.py forecast           # Pipeline forecast
"""

import sys
import uvicorn


def run_web():
    """Start the FastAPI web server."""
    from dotenv import load_dotenv
    load_dotenv()
    print("Starting Sales Assistant web UI at http://localhost:8000")
    uvicorn.run(
        "src.sales_assistant.api:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info",
    )


def run_cli():
    """Run CLI commands."""
    from src.sales_assistant.cli import app
    app()


if __name__ == "__main__":
    if len(sys.argv) == 1:
        # No args — start web server
        run_web()
    else:
        # CLI command
        run_cli()
