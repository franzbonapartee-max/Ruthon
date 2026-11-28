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
