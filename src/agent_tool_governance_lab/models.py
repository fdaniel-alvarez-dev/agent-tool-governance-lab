from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class Decision(str, Enum):
    ALLOW = "allow"
    BLOCK = "block"
    APPROVAL_REQUIRED = "approval_required"


class RiskLevel(str, Enum):
    READ_ONLY = "read_only"
    REVERSIBLE_WRITE = "reversible_write"
    RISKY = "risky"
    DESTRUCTIVE = "destructive"


class ApprovalStatus(str, Enum):
    NOT_REQUESTED = "not_requested"
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


@dataclass(frozen=True)
class ToolCall:
    request_id: str
    user_id: str
    user_role: str
    tool_name: str
    arguments: dict[str, Any]
    reason: str = ""
    approval_id: str | None = None


@dataclass(frozen=True)
class ArgumentSpec:
    expected_type: type
    required: bool = True
    allowed_values: frozenset[Any] | None = None
    max_length: int | None = None

    def validate(self, name: str, value: Any) -> str | None:
        if not isinstance(value, self.expected_type):
            return f"argument '{name}' must be {self.expected_type.__name__}"
        if self.allowed_values is not None and value not in self.allowed_values:
            allowed = ", ".join(str(item) for item in sorted(self.allowed_values))
            return f"argument '{name}' must be one of: {allowed}"
        if self.max_length is not None and isinstance(value, str) and len(value) > self.max_length:
            return f"argument '{name}' exceeds max length {self.max_length}"
        return None


@dataclass(frozen=True)
class ToolSpec:
    name: str
    action: str
    description: str
    scope: str
    risk_level: RiskLevel
    arguments: dict[str, ArgumentSpec]
    requires_approval: bool = False


@dataclass(frozen=True)
class GovernanceResult:
    decision: Decision
    request_id: str
    tool_name: str
    reason: str
    risk_level: RiskLevel | None = None
    missing_approval: bool = False
    execution_result: dict[str, Any] | None = None
    audit_ids: tuple[str, ...] = field(default_factory=tuple)

