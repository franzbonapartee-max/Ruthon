from pc_agent.config import AgentConfig

def test_default_config_is_conservative() -> None:
    config = AgentConfig()
    assert config.max_steps == 25
    assert config.require_confirmation_for_sensitive_actions is True
