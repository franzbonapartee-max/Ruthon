from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any

from .actions import Action
from .brain import Brain, BrainRequest, BrainResponse
from .config import AgentConfig
from .executor import ActionExecutor
from .memory import AgentMemory
from .recovery import RecoveryManager
from .verifier import VerificationResult, Verifier


class RunStatus(str, Enum):
    COMPLETED = "completed"
    MAX_STEPS = "max_steps"
    FAILED = "failed"
    STOPPED = "stopped"


@dataclass(frozen=True)
class StepTrace:
    action: Action
    verification: VerificationResult | None
    attempts: int
    error: str | None = None


@dataclass(frozen=True)
class AgentRunResult:
    status: RunStatus
    goal: str
    steps: tuple[StepTrace, ...] = ()
    rationale: tuple[str, ...] = ()
    error: str | None = None

    @property
    def completed(self) -> bool:
        return self.status is RunStatus.COMPLETED


class Agent:
    """Closed-loop Ruthon coordinator.

    Perceive -> Brain -> Action -> Perceive -> Verify -> Recover -> repeat.
    """

    def __init__(
        self,
        brain: Brain,
        perception: Any,
        executor: ActionExecutor,
        verifier: Verifier,
        recovery: RecoveryManager | None = None,
        *,
        config: AgentConfig | None = None,
    ) -> None:
        self.config = config or AgentConfig()
        self.brain = brain
        self.perception = perception
        self.executor = executor
        self.verifier = verifier
        self.recovery = recovery or RecoveryManager()
        self.memory = AgentMemory()

    def run(self, goal: str) -> AgentRunResult:
        if not goal.strip():
            raise ValueError("goal must not be empty")

        traces: list[StepTrace] = []
        rationales: list[str] = []

        try:
            observation = self.perception.capture()

            for _ in range(self.config.max_steps):
                request = BrainRequest(
                    goal=goal,
                    observation=observation,
                    available_actions=tuple(action_type.value for action_type in self._action_types()),
                )
                response = self.brain.decide(request)

                if response.rationale:
                    rationales.append(response.rationale)

                if response.done and not response.actions:
                    return AgentRunResult(
                        RunStatus.COMPLETED,
                        goal,
                        tuple(traces),
                        tuple(rationales),
                    )

                if not response.actions:
                    return AgentRunResult(
                        RunStatus.FAILED,
                        goal,
                        tuple(traces),
                        tuple(rationales),
                        "brain returned neither actions nor done=True",
                    )

                for raw_action in response.actions:
                    action = raw_action if isinstance(raw_action, Action) else Action.from_dict(raw_action)
                    trace = self._execute_verified_action(action, observation)
                    traces.append(trace)

                    if trace.error is not None:
                        return AgentRunResult(
                            RunStatus.FAILED,
                            goal,
                            tuple(traces),
                            tuple(rationales),
                            trace.error,
                        )

                    observation = self.perception.capture()

            return AgentRunResult(
                RunStatus.MAX_STEPS,
                goal,
                tuple(traces),
                tuple(rationales),
                "maximum agent steps reached",
            )
        except Exception as exc:
            return AgentRunResult(
                RunStatus.STOPPED,
                goal,
                tuple(traces),
                tuple(rationales),
                str(exc),
            )

    def _execute_verified_action(self, action: Action, before: Any) -> StepTrace:
        attempts = 0
        last_verification: VerificationResult | None = None

        while attempts <= self.config.max_retries_per_action:
            attempts += 1
            try:
                self.executor.execute(action)
                after = self.perception.capture()
                verification = self.verifier.verify(before, after, action)
                last_verification = verification

                if verification.success:
                    return StepTrace(action, verification, attempts)

                decision = self.recovery.recover(
                    RuntimeError(verification.reason or "verification failed"),
                    {"action": action, "attempt": attempts, "verification": verification},
                )
                if not decision.should_retry:
                    return StepTrace(
                        action,
                        verification,
                        attempts,
                        verification.reason or decision.reason,
                    )
            except Exception as exc:
                decision = self.recovery.recover(
                    exc,
                    {"action": action, "attempt": attempts},
                )
                if not decision.should_retry:
                    return StepTrace(action, last_verification, attempts, str(exc))

        reason = last_verification.reason if last_verification else "action failed"
        return StepTrace(action, last_verification, attempts, reason)

    @staticmethod
    def _action_types() -> tuple[Any, ...]:
        from .actions import ActionType
        return tuple(ActionType)
