from dataclasses import dataclass

@dataclass(frozen=True)
class VerificationResult:
    success: bool
    confidence: float
    reason: str = ""

class Verifier:
    def verify(self, before: object, after: object, action: object) -> VerificationResult:
        raise NotImplementedError
