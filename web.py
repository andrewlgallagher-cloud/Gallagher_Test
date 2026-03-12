"""Launch the Sales Assistant web UI.

Run with:
    python web.py
Then open http://localhost:5000 in your browser.
"""
from sales_assistant.ui.web import run

if __name__ == "__main__":
    run(host="127.0.0.1", port=5000)
