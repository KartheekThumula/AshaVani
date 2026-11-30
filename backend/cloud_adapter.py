"""Optional cloud voice/LLM adapter with graceful zero-key fallback."""

import os
from typing import Any, Dict


class CloudAIAdapter:
    """Adapter stub for Sarvam AI / Bhashini / LLM providers.

    Ensures the application starts and operates fully without secret keys,
    while surfacing a transparent status message to the UI.
    """

    def __init__(self) -> None:
        self.provider = os.getenv("CLOUD_AI_PROVIDER", "sarvam").strip() or "sarvam"
        self.api_key = os.getenv("CLOUD_AI_API_KEY", "").strip()

    @property
    def is_configured(self) -> bool:
        return bool(self.api_key)

    def get_status(self) -> Dict[str, Any]:
        if self.is_configured:
            return {
                "cloud_enabled": True,
                "provider": self.provider,
                "engine_mode": f"Hybrid ({self.provider.title()} + Deterministic Triage)",
                "message": f"Connected to {self.provider.title()} adapter with local safety checks.",
            }
        return {
            "cloud_enabled": False,
            "provider": self.provider,
            "engine_mode": "Offline Clinical Engine",
            "message": "Cloud AI key not set — running Offline Clinical Engine (zero-key mode).",
        }