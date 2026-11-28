from dataclasses import dataclass

from pc_agent.actions import Action, ActionType
from pc_agent.agent import Agent, RunStatus
from pc_agent.brain import BrainRequest, BrainResponse
from pc_agent.computer import DryRunComputerController
from pc_agent.executor import ActionExecutor
from pc_agent.recovery import RecoveryManager
from pc_agent.verifier import VerificationResult


@dataclass
class Observation:
    value: int


class FakePerception:
    def __init__(self) -> None:
        self.count = 0

    def capture(self) -> Observation:
        self.count += 1
        return Observation(self.count)


class SequenceBrain:
    def __init__(self) -> None:
        self.calls = 0

    def decide(self, request: BrainRequest) -> BrainResponse:
        self.calls += 1
        if self.calls == 1:
            return BrainResponse(
                rationale="perform a test click",
                actions=({"type": "click", "arguments": {"x": 10, "y": 20}},),
            )
        return BrainResponse(rationale="goal complete", actions=(), done=True)


class AlwaysVerify:
    def verify(self, before, after, action) -> VerificationResult:
        return VerificationResult(True, 1.0, "test verifier")


def test_agent_runs_closed_loop_to_completion() -> None:
    computer = DryRunComputerController()
    brain = SequenceBrain()
    perception = FakePerception()
    agent = Agent(
        brain=brain,
        perception=perception,
        executor=ActionExecutor(computer),
        verifier=AlwaysVerify(),
        recovery=RecoveryManager(),
    )

    result = agent.run("perform the test")

    assert result.status is RunStatus.COMPLETED
    assert len(result.steps) == 1
    assert computer.events[0][0] == "click"
    assert perception.count >= 3
    assert brain.calls == 2


def test_agent_rejects_empty_goal() -> None:
    computer = DryRunComputerController()
    agent = Agent(
        brain=SequenceBrain(),
        perception=FakePerception(),
        executor=ActionExecutor(computer),
        verifier=AlwaysVerify(),
    )

    try:
        agent.run(" ")
    except ValueError as exc:
        assert "goal" in str(exc)
    else:
        raise AssertionError("expected ValueError")


def test_action_from_dict_preserves_structured_arguments() -> None:
    action = Action.from_dict({"type": "press", "arguments": {"key": "enter"}})
    assert action.type is ActionType.PRESS
    assert action.arguments["key"] == "enter"
