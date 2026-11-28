from PIL import Image

from pc_agent.perception import ActiveWindowInfo, MonitorInfo, OCRText, ScreenObservation


def test_screen_observation_is_structured() -> None:
    image = Image.new("RGB", (1280, 720))
    observation = ScreenObservation(
        image=image,
        width=1280,
        height=720,
        monitors=(MonitorInfo(0, 0, 1280, 720, "Display", True),),
        active_window=ActiveWindowInfo("Test", 10, 20, 500, 400, 123),
        ocr=(OCRText("Hello", 97.5, 20, 30, 80, 20),),
    )

    assert observation.width == 1280
    assert observation.height == 720
    assert observation.monitors[0].is_primary is True
    assert observation.active_window.title == "Test"
    assert observation.ocr[0].text == "Hello"


def test_empty_observation_can_represent_missing_optional_data() -> None:
    image = Image.new("RGB", (10, 10))
    observation = ScreenObservation(image=image, width=10, height=10)

    assert observation.active_window is None
    assert observation.monitors == ()
    assert observation.ocr == ()
