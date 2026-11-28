# Phase 3 - Closed Loop

Phase 3 connects Ruthon's eyes, brain, hands, and verification layer.

## Core loop

Perceive -> Brain -> Action -> Execute -> Perceive -> Verify -> Recover -> repeat.

The Agent coordinator owns the loop. It does not know vendor-specific model details and does not call PyAutoGUI directly.

## Safety boundaries

- The brain emits structured actions instead of arbitrary Python.
- ActionExecutor is the only path from actions to the computer interface.
- The computer controller can be replaced with DryRunComputerController.
- Each action is followed by a fresh observation and verification.
- Retry count is bounded by AgentConfig.max_retries_per_action.
- The whole run is bounded by AgentConfig.max_steps.
- Exceptions are converted into an explicit failed/stopped result instead of being silently ignored.

## Verification

The initial ObservationVerifier uses active-window changes, OCR changes, and sampled image changes as evidence that a state-changing action had an effect.

This is deliberately only a first layer. A later vision-aware verifier should reason about the intended UI state rather than merely detecting pixel differences.

## Brain independence

The loop consumes the generic Brain protocol from Phase 2. A future adapter can target OpenAI/GPT, Claude, Grok, local models, or another provider without changing the core loop.

## Result

Agent.run(goal) returns an AgentRunResult containing:

- final status
- step history
- brain rationales
- error information when applicable

Phase 3 turns Ruthon from separate components into one inspectable control system.
