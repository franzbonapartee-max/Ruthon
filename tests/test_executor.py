import pytest

from pc_agent.actions import Action, ActionType
from pc_agent.computer import DryRunComputerController, EmergencyStop, Point, StopController
from pc_agent.executor import ActionExecutor


def test_executor_translates_actions() -> None:
    computer = DryRunComputerController()
    executor = ActionExecutor(computer)
    executor.execute(Action(ActionType.MOVE, {"x": 100, "y": 200}))
    executor.execute(Action(ActionType.CLICK, {"x": 100, "y": 200}))
    executor.execute(Action(ActionType.TYPE, {"text": "hello"}))
    executor.execute(Action(ActionType.HOTKEY, {"keys": ["ctrl", "l"]}))
    executor.execute(Action(ActionType.SCROLL, {"clicks": -3}))
    executor.execute(Action(ActionType.DRAG, {"start_x": 1, "start_y": 2, "end_x": 5, "end_y": 6}))
    assert computer.events[0] == ("move", (Point(100, 200),))
    assert computer.events[1][0] == "click"
    assert computer.events[2] == ("type", ("hello", 0.0))
    assert computer.events[3] == ("hotkey", ("ctrl", "l"))
    assert computer.events[4] == ("scroll", (-3,))
    assert computer.events[5][0] == "drag"


def test_stop_controller_blocks_actions() -> None:
    stop = StopController()
    computer = DryRunComputerController(stop=stop)
    stop.request_stop()
    with pytest.raises(EmergencyStop):
        computer.press("enter")


def test_stop_controller_can_reset() -> None:
    stop = StopController()
    computer = DryRunComputerController(stop=stop)
    stop.request_stop()
    with pytest.raises(EmergencyStop):
        computer.press("a")
    stop.reset()
    computer.press("b")
    assert computer.events == [("press", ("b",))]
