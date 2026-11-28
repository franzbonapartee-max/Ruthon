"""Low-level computer I/O boundary."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Point:
    x: int
    y: int

class ComputerController:
    """OS interaction boundary; kept separate for safe testing."""
    def move_mouse(self, point: Point) -> None: raise NotImplementedError
    def click(self, point: Point) -> None: raise NotImplementedError
    def type_text(self, text: str) -> None: raise NotImplementedError
    def press(self, key: str) -> None: raise NotImplementedError