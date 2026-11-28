from dataclasses import dataclass
from enum import Enum
from typing import Any


class ActionType(str, Enum):
    MOVE = "move"
    CLICK = "click"
    TYPE = "type"
    PRESS = "press"
    SCROLL = "scroll"
    DRAG = "drag"
    HOTKEY = "hotkey"
    WAIT = "wait"


@dataclass(frozen=True)
class Action:
    type: ActionType
    arguments: dict[str, Any]

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Action":
        if not isinstance(data, dict):
            raise TypeError("action must be a dictionary")

        raw_type = data.get("type")
        if raw_type is None:
            raise ValueError("action is missing 'type'")

        raw_arguments = data.get("arguments", {})
        if not isinstance(raw_arguments, dict):
            raise TypeError("action 'arguments' must be a dictionary")

        try:
            action_type = ActionType(str(raw_type))
        except ValueError as exc:
            raise ValueError(f"unsupported action type: {raw_type!r}") from exc

        return cls(type=action_type, arguments=dict(raw_arguments))

    def to_dict(self) -> dict[str, Any]:
        return {"type": self.type.value, "arguments": dict(self.arguments)}
