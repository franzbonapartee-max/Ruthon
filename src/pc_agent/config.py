from dataclasses import dataclass


@dataclass(frozen=True)
class AgentConfig:
    max_steps: int = 25
    max_retries_per_action: int = 1
    action_timeout_seconds: float = 10.0
    screenshot_interval_seconds: float = 0.5
    require_confirmation_for_sensitive_actions: bool = True
