"""Sales Assistant — main entry point.

Run with:
    python main.py                    # Interactive chat
    python main.py --demo             # Demo mode
    python main.py --workflow briefing  # Run specific workflow
    python main.py workflow list      # List workflows
"""
from sales_assistant.ui.cli import app

if __name__ == "__main__":
    app()
