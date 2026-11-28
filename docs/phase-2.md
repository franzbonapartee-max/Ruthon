# Phase 2 - Act

Phase 2 gives Ruthon hands while keeping those hands behind a narrow interface.

## Computer capabilities

- Mouse movement
- Clicking
- Text entry
- Individual key presses
- Hotkeys
- Scrolling
- Dragging
- Controlled waits
- Software emergency stop

The real implementation is PyAutoGUIController. Tests use DryRunComputerController, which records actions without touching the real desktop.

PyAutoGUI's native failsafe remains enabled. Ruthon also checks a thread-safe stop flag before each action.

## Action boundary

The model never calls PyAutoGUI directly. It emits a structured Action, and ActionExecutor translates that action into a ComputerController call.

Brain -> Action -> Executor -> Computer

## Brain boundary

Ruthon's reasoning backend is intentionally vendor-neutral. Brain is a small decide() protocol.

Supported design targets include OpenAI/GPT, Anthropic/Claude, xAI/Grok, local/self-hosted models, or another provider with an adapter.

Phase 2 defines the interface but does not hard-code vendor SDKs or API keys. Provider adapters can be added independently.

## Next

Phase 3 should connect Perception -> Brain -> ActionExecutor -> Computer -> Perception and add verification so Ruthon can tell whether an action actually worked.
