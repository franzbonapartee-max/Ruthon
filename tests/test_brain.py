import pytest

from pc_agent.brain import BrainConfig, BrainRequest, UnconfiguredBrain


def test_brain_is_provider_agnostic() -> None:
    brain = UnconfiguredBrain(BrainConfig(provider="anthropic", model="claude"))
    request = BrainRequest(goal="open a browser", observation={}, available_actions=("click",))
    assert request.goal == "open a browser"
    assert brain.config.provider == "anthropic"
    assert brain.config.model == "claude"


def test_unconfigured_brain_fails_closed() -> None:
    brain = UnconfiguredBrain(BrainConfig(provider="xai", model="grok"))
    with pytest.raises(NotImplementedError):
        brain.decide(BrainRequest("goal", {}, ("click",)))
