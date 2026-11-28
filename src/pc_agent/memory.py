from dataclasses import dataclass, field

@dataclass
class AgentMemory:
    facts: dict[str, str] = field(default_factory=dict)
    def remember(self, key: str, value: str) -> None: self.facts[key] = value
    def recall(self, key: str) -> str | None: return self.facts.get(key)
