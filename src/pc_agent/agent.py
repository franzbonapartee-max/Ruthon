from .config import AgentConfig
from .memory import AgentMemory

class Agent:
    def __init__(self, config: AgentConfig | None = None) -> None:
        self.config = config or AgentConfig()
        self.memory = AgentMemory()

    def run(self, goal: str) -> None:
        if not goal.strip(): raise ValueError("goal must not be empty")
        raise NotImplementedError("The autonomous loop is not enabled yet.")
