"""Configuration loader."""

import os
from pathlib import Path
from dotenv import load_dotenv


def load_config(env_file: str = ".env") -> dict:
    """Load configuration from environment file."""
    env_path = Path(env_file)
    if env_path.exists():
        load_dotenv(env_path)
    else:
        # Try parent directories
        for parent in Path.cwd().parents:
            env_candidate = parent / ".env"
            if env_candidate.exists():
                load_dotenv(env_candidate)
                break

    return {
        "anthropic_api_key": os.getenv("ANTHROPIC_API_KEY"),
        "apollo_api_key": os.getenv("APOLLO_API_KEY"),
        "gong_access_key": os.getenv("GONG_ACCESS_KEY"),
        "gong_secret": os.getenv("GONG_ACCESS_KEY_SECRET"),
        "granola_api_key": os.getenv("GRANOLA_API_KEY"),
        "hubspot_api_key": os.getenv("HUBSPOT_API_KEY"),
        "sender_email": os.getenv("SENDER_EMAIL"),
        "sender_name": os.getenv("SENDER_NAME", "Sales Rep"),
    }
