from dataclasses import dataclass
from typing import Literal

Severity = Literal["info", "warning", "critical"]

@dataclass(frozen=True)
class Alert:
    rule: str
    severity: Severity
    subject: str
    message: str
    metadata: dict | None = None
