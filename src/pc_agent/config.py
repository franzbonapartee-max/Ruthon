"""Runtime configuration for Ruthon."""
from dataclasses import dataclass

@dataclass(frozen=True)
class AgentConfig:
    max_steps: int = 25
    action_timeout_seconds: float = 10.0
    screenshot_interval_seconds: float = 0.5
    require_confirmation_for_sensitive_actions: bool = True