"""Configuration management for the Sales Assistant."""
import os
from dataclasses import dataclass, field
from pathlib import Path
from dotenv import load_dotenv

# Load .env file from project root
load_dotenv(Path(__file__).parent.parent / ".env")


@dataclass
class SellerProfile:
    name: str = ""
    email: str = ""
    company: str = ""
    title: str = ""

    def __post_init__(self):
        self.name = os.getenv("SELLER_NAME", self.name or "Sales Rep")
        self.email = os.getenv("SELLER_EMAIL", self.email or "")
        self.company = os.getenv("SELLER_COMPANY", self.company or "")
        self.title = os.getenv("SELLER_TITLE", self.title or "Account Executive")


@dataclass
class Config:
    # Anthropic
    anthropic_api_key: str = field(default_factory=lambda: os.getenv("ANTHROPIC_API_KEY", ""))
    model: str = "claude-opus-4-6"

    # Apollo.io
    apollo_api_key: str = field(default_factory=lambda: os.getenv("APOLLO_API_KEY", ""))
    apollo_base_url: str = field(default_factory=lambda: os.getenv("APOLLO_BASE_URL", "https://api.apollo.io/v1"))

    # Gong
    gong_access_key: str = field(default_factory=lambda: os.getenv("GONG_ACCESS_KEY", ""))
    gong_access_key_secret: str = field(default_factory=lambda: os.getenv("GONG_ACCESS_KEY_SECRET", ""))
    gong_base_url: str = field(default_factory=lambda: os.getenv("GONG_BASE_URL", "https://api.gong.io"))

    # Granola
    granola_api_key: str = field(default_factory=lambda: os.getenv("GRANOLA_API_KEY", ""))
    granola_base_url: str = field(default_factory=lambda: os.getenv("GRANOLA_BASE_URL", "https://api.granola.ai/v1"))

    # CRM
    crm_type: str = field(default_factory=lambda: os.getenv("CRM_TYPE", "salesforce"))
    salesforce_access_token: str = field(default_factory=lambda: os.getenv("SALESFORCE_ACCESS_TOKEN", ""))
    salesforce_instance_url: str = field(default_factory=lambda: os.getenv("SALESFORCE_INSTANCE_URL", ""))
    hubspot_api_key: str = field(default_factory=lambda: os.getenv("HUBSPOT_API_KEY", ""))

    # Email
    email_provider: str = field(default_factory=lambda: os.getenv("EMAIL_PROVIDER", "sendgrid"))
    sendgrid_api_key: str = field(default_factory=lambda: os.getenv("SENDGRID_API_KEY", ""))

    # Feature flags
    use_live_apollo: bool = field(default_factory=lambda: os.getenv("USE_LIVE_APOLLO", "false").lower() == "true")
    use_live_gong: bool = field(default_factory=lambda: os.getenv("USE_LIVE_GONG", "false").lower() == "true")
    use_live_granola: bool = field(default_factory=lambda: os.getenv("USE_LIVE_GRANOLA", "false").lower() == "true")
    use_live_crm: bool = field(default_factory=lambda: os.getenv("USE_LIVE_CRM", "false").lower() == "true")
    use_live_email: bool = field(default_factory=lambda: os.getenv("USE_LIVE_EMAIL", "false").lower() == "true")

    # Seller
    seller: SellerProfile = field(default_factory=SellerProfile)


# Global config instance
config = Config()
