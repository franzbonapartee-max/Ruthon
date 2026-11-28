from dataclasses import dataclass, field
from .actions import Action

@dataclass
class Plan:
    goal: str
    actions: list[Action] = field(default_factory=list)

class Planner:
    def make_plan(self, goal: str, observation: object) -> Plan: raise NotImplementedError
