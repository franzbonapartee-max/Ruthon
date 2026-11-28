from __future__ import annotations

import hashlib
from dataclasses import dataclass
from typing import Any, Protocol

from .actions import Action, ActionType


@dataclass(frozen=True)
class VerificationResult:
    success: bool
    confidence: float
    reason: str = ""


class Verifier(Protocol):
    def verify(
        self,
        before: Any,
        after: Any,
        action: Action,
    ) -> VerificationResult:
        ...


class ObservationVerifier:
    """Conservative first-pass verifier for desktop state transitions.

    It treats successful execution as sufficient for actions that normally
    do not change visible state, while using window/OCR/image differences as
    evidence for state-changing actions. Later vision-aware verification can
    replace this component without changing the agent loop.
    """

    def __init__(self, *, image_sample_bytes: int = 65536) -> None:
        self.image_sample_bytes = max(1024, image_sample_bytes)

    def verify(
        self,
        before: Any,
        after: Any,
        action: Action,
    ) -> VerificationResult:
        if action.type in {ActionType.MOVE, ActionType.WAIT}:
            return VerificationResult(True, 0.55, "action executed; visible state change not required")

        if before is None or after is None:
            return VerificationResult(True, 0.25, "no observations available; execution did not raise")

        if getattr(before, "active_window", None) != getattr(after, "active_window", None):
            return VerificationResult(True, 0.90, "active window changed")

        if getattr(before, "ocr", None) != getattr(after, "ocr", None):
            return VerificationResult(True, 0.90, "OCR state changed")

        before_image = getattr(before, "image", None)
        after_image = getattr(after, "image", None)

        if before_image is not None and after_image is not None:
            before_hash = self._image_digest(before_image)
            after_hash = self._image_digest(after_image)
            if before_hash != after_hash:
                return VerificationResult(True, 0.82, "screen image changed")

        return VerificationResult(
            False,
            0.35,
            "action executed but no observable state change was detected",
        )

    def _image_digest(self, image: Any) -> str:
        if hasattr(image, "tobytes"):
            payload = image.tobytes()[: self.image_sample_bytes]
        else:
            payload = bytes(str(image), "utf-8")
        return hashlib.sha256(payload).hexdigest()
