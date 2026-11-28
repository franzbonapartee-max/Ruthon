from __future__ import annotations

from .actions import Action, ActionType
from .computer import ComputerController, Point


class ActionExecutor:
    """Translate structured actions into computer-controller calls."""

    def __init__(self, computer: ComputerController) -> None:
        self.computer = computer

    def execute(self, action: Action) -> None:
        args = action.arguments
        match action.type:
            case ActionType.MOVE:
                self.computer.move_mouse(Point(int(args["x"]), int(args["y"])))
            case ActionType.CLICK:
                self.computer.click(Point(int(args["x"]), int(args["y"])), button=str(args.get("button", "left")), clicks=int(args.get("clicks", 1)))
            case ActionType.TYPE:
                self.computer.type_text(str(args["text"]), interval=float(args.get("interval", 0.0)))
            case ActionType.PRESS:
                self.computer.press(str(args["key"]))
            case ActionType.HOTKEY:
                keys = tuple(str(key) for key in args["keys"])
                if not keys:
                    raise ValueError("hotkey requires at least one key")
                self.computer.hotkey(*keys)
            case ActionType.SCROLL:
                self.computer.scroll(int(args["clicks"]))
            case ActionType.DRAG:
                self.computer.drag(Point(int(args["start_x"]), int(args["start_y"])), Point(int(args["end_x"]), int(args["end_y"])), duration=float(args.get("duration", 0.2)))
            case ActionType.WAIT:
                self.computer.wait(float(args["seconds"]))
            case _:
                raise ValueError(f"unsupported action type: {action.type}")
