from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Protocol

from PIL import Image
from mss import MSS


@dataclass(frozen=True)
class MonitorInfo:
    left: int
    top: int
    width: int
    height: int
    name: str | None = None
    is_primary: bool | None = None


@dataclass(frozen=True)
class ActiveWindowInfo:
    title: str
    left: int
    top: int
    width: int
    height: int
    handle: int | None = None


@dataclass(frozen=True)
class OCRText:
    text: str
    confidence: float
    left: int
    top: int
    width: int
    height: int


@dataclass(frozen=True)
class ScreenObservation:
    image: Image.Image
    width: int
    height: int
    monitors: tuple[MonitorInfo, ...] = ()
    active_window: ActiveWindowInfo | None = None
    ocr: tuple[OCRText, ...] = ()


class OCRProvider(Protocol):
    def extract(self, image: Image.Image) -> tuple[OCRText, ...]:
        ...


class TesseractOCR:
    def __init__(self, language: str = "eng") -> None:
        self.language = language

    def extract(self, image: Image.Image) -> tuple[OCRText, ...]:
        import pytesseract
        from pytesseract import Output

        data = pytesseract.image_to_data(
            image,
            lang=self.language,
            output_type=Output.DICT,
        )

        results: list[OCRText] = []
        for i, raw_text in enumerate(data["text"]):
            text = raw_text.strip()
            if not text:
                continue
            try:
                confidence = float(data["conf"][i])
            except (TypeError, ValueError):
                confidence = -1.0

            results.append(
                OCRText(
                    text=text,
                    confidence=confidence,
                    left=int(data["left"][i]),
                    top=int(data["top"][i]),
                    width=int(data["width"][i]),
                    height=int(data["height"][i]),
                )
            )

        return tuple(results)


class ActiveWindowProvider(Protocol):
    def get(self) -> ActiveWindowInfo | None:
        ...


class WindowsActiveWindowProvider:
    def get(self) -> ActiveWindowInfo | None:
        import ctypes
        from ctypes import wintypes

        user32 = ctypes.windll.user32
        hwnd = user32.GetForegroundWindow()
        if not hwnd:
            return None

        length = user32.GetWindowTextLengthW(hwnd)
        buffer = ctypes.create_unicode_buffer(length + 1)
        user32.GetWindowTextW(hwnd, buffer, length + 1)

        rect = wintypes.RECT()
        if not user32.GetWindowRect(hwnd, ctypes.byref(rect)):
            return ActiveWindowInfo(buffer.value, 0, 0, 0, 0, hwnd)

        return ActiveWindowInfo(
            title=buffer.value,
            left=rect.left,
            top=rect.top,
            width=max(0, rect.right - rect.left),
            height=max(0, rect.bottom - rect.top),
            handle=hwnd,
        )


class Perception:
    def __init__(
        self,
        *,
        ocr: OCRProvider | None = None,
        active_window: ActiveWindowProvider | None = None,
    ) -> None:
        self._mss = MSS()
        self._ocr = ocr
        self._active_window = active_window or (
            WindowsActiveWindowProvider() if _is_windows() else None
        )

    def capture(self) -> ScreenObservation:
        monitor = self._mss.monitors[0]
        screenshot = self._mss.grab(monitor)
        image = Image.frombytes("RGB", screenshot.size, screenshot.rgb)

        monitors = tuple(
            MonitorInfo(
                left=m.left,
                top=m.top,
                width=m.width,
                height=m.height,
                name=getattr(m, "name", None),
                is_primary=getattr(m, "is_primary", None),
            )
            for m in self._mss.monitors[1:]
        )

        active = self._active_window.get() if self._active_window else None
        ocr = self._ocr.extract(image) if self._ocr else ()

        return ScreenObservation(
            image=image,
            width=image.width,
            height=image.height,
            monitors=monitors,
            active_window=active,
            ocr=ocr,
        )

    def close(self) -> None:
        self._mss.close()

    def __enter__(self) -> "Perception":
        return self

    def __exit__(self, exc_type: Any, exc_value: Any, traceback: Any) -> None:
        self.close()


def _is_windows() -> bool:
    import sys
    return sys.platform == "win32"
