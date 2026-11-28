from dataclasses import dataclass
from typing import Any

@dataclass(frozen=True)
class ScreenObservation:
    image: Any
    width: int
    height: int

class Perception:
    def capture(self) -> ScreenObservation: raise NotImplementedError
