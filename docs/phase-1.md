# Phase 1 - Perception

Phase 1 gives Ruthon eyes.

## Pipeline

1. MSS captures the complete virtual desktop.
2. Monitor geometry is normalized into MonitorInfo.
3. Windows foreground-window APIs provide active-window metadata.
4. Optional Tesseract OCR extracts text regions and confidence scores.
5. Everything is returned as one immutable ScreenObservation.

MSS exposes the combined virtual desktop as monitor index 0 and individual displays after it. Ruthon uses the combined desktop so coordinates remain useful when multiple monitors are attached.

## OCR

The Python pytesseract package is only the Python bridge. The Tesseract executable must also be installed on the machine and available to Ruthon's process.

OCR is deliberately optional at this stage. A future vision layer can combine OCR with UI and object detection rather than treating text as the entire screen model.

## Windows

The active-window provider uses the Windows GetForegroundWindow API and reads its title and bounding rectangle. The provider is isolated so other operating systems can get their own implementation later.

## Result

A single capture gives Ruthon:
- screenshot pixels
- virtual desktop width and height
- monitor positions and dimensions
- active window title and rectangle
- OCR text regions with confidence and coordinates

This is the observation contract that later planning and verification layers will consume.
