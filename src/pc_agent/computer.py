from __future__ import annotations

import threading
import time
from dataclasses import dataclass
from typing import Any, Protocol


class EmergencyStop(Exception):
    """Raised when Ruthon's computer-control stop has been requested."""


@dataclass(frozen=True)
class Point:
    x: int
    y: int


class StopController:
    """Thread-safe software kill switch for computer actions."""

    def __init__(self) -> None:
        self._event = threading.Event()

    def request_stop(self) -> None:
        self._event.set()

    def reset(self) -> None:
        self._event.clear()

    @property
    def is_stopped(self) -> bool:
        return self._event.is_set()

    def check(self) -> None:
        if self._event.is_set():
            raise EmergencyStop("Ruthon emergency stop is active")


class ComputerController(Protocol):
    def move_mouse(self, point: Point) -> None: ...
    def click(self, point: Point, button: str = "left", clicks: int = 1) -> None: ...
    def type_text(self, text: str, interval: float = 0.0) -> None: ...
    def press(self, key: str) -> None: ...
    def hotkey(self, *keys: str) -> None: ...
    def scroll(self, clicks: int) -> None: ...
    def drag(self, start: Point, end: Point, duration: float = 0.2) -> None: ...
    def wait(self, seconds: float) -> None: ...


class PyAutoGUIController:
    """Real desktop controller backed by PyAutoGUI."""

    def __init__(self, *, stop: StopController | None = None) -> None:
        import pyautogui

        self._pyautogui = pyautogui
        self._stop = stop or StopController()
        self._pyautogui.FAILSAFE = True
        self._pyautogui.PAUSE = 0.05

    @property
    def stop_controller(self) -> StopController:
        return self._stop

    def _check(self) -> None:
        self._stop.check()

    def move_mouse(self, point: Point) -> None:
        self._check()
        self._pyautogui.moveTo(point.x, point.y)

    def click(self, point: Point, button: str = "left", clicks: int = 1) -> None:
        self._check()
        self._pyautogui.click(point.x, point.y, clicks=clicks, button=button)

    def type_text(self, text: str, interval: float = 0.0) -> None:
        self._check()
        self._pyautogui.write(text, interval=interval)

    def press(self, key: str) -> None:
        self._check()
        self._pyautogui.press(key)

    def hotkey(self, *keys: str) -> None:
        self._check()
        self._pyautogui.hotkey(*keys)

    def scroll(self, clicks: int) -> None:
        self._check()
        self._pyautogui.scroll(clicks)

    def drag(self, start: Point, end: Point, duration: float = 0.2) -> None:
        self._check()
        self._pyautogui.moveTo(start.x, start.y)
        self._pyautogui.dragTo(end.x, end.y, duration=duration, button="left")

    def wait(self, seconds: float) -> None:
        if seconds < 0:
            raise ValueError("seconds must be non-negative")
        deadline = time.monotonic() + seconds
        while True:
            self._check()
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                return
            time.sleep(min(remaining, 0.05))


class DryRunComputerController:
    """Records actions without touching the desktop."""

    def __init__(self, *, stop: StopController | None = None) -> None:
        self.stop = stop or StopController()
        self.events: list[tuple[str, tuple[Any, ...]]] = []

    def _check(self) -> None:
        self.stop.check()

    def move_mouse(self, point: Point) -> None:
        self._check()
        self.events.append(("move", (point,)))

    def click(self, point: Point, button: str = "left", clicks: int = 1) -> None:
        self._check()
        self.events.append(("click", (point, button, clicks)))

    def type_text(self, text: str, interval: float = 0.0) -> None:
        self._check()
        self.events.append(("type", (text, interval)))

    def press(self, key: str) -> None:
        self._check()
        self.events.append(("press", (key,)))

    def hotkey(self, *keys: str) -> None:
        self._check()
        self.events.append(("hotkey", keys))

    def scroll(self, clicks: int) -> None:
        self._check()
        self.events.append(("scroll", (clicks,)))

    def drag(self, start: Point, end: Point, duration: float = 0.2) -> None:
        self._check()
        self.events.append(("drag", (start, end, duration)))

    def wait(self, seconds: float) -> None:
        if seconds < 0:
            raise ValueError("seconds must be non-negative")
        self._check()
        self.events.append(("wait", (seconds,)))
