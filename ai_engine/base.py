"""Base interfaces and honest status definitions for AI providers."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

Capability = Literal["story", "image", "audio", "video"]
RunLocation = Literal["android_local", "free_api", "volunteer_gpu", "external_gpu"]
JobStatus = Literal["queued", "running", "completed", "failed", "needs_provider"]


@dataclass
class ProviderInfo:
    id: str
    name: str
    capability: Capability
    run_location: RunLocation
    configured: bool
    free_tier_summary: str
    limitations: str
    setup_hint: str
    env_keys: list[str] = field(default_factory=list)
    max_clip_sec: int | None = None

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "capability": self.capability,
            "run_location": self.run_location,
            "configured": self.configured,
            "free_tier_summary": self.free_tier_summary,
            "limitations": self.limitations,
            "setup_hint": self.setup_hint,
            "env_keys": self.env_keys,
            "max_clip_sec": self.max_clip_sec,
        }
