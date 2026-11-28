from dataclasses import dataclass

@dataclass(frozen=True)
class RecoveryDecision:
    should_retry: bool
    reason: str

class RecoveryManager:
    def recover(self, error: Exception, context: object) -> RecoveryDecision:
        return RecoveryDecision(False, str(error))
