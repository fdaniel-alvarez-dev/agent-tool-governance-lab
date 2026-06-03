from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any
from uuid import uuid4

from agent_tool_governance_lab.models import Decision, RiskLevel, ToolCall


@dataclass(frozen=True)
class AuditRecord:
    audit_id: str
    timestamp_utc: str
    request_id: str
    user_id: str
    user_role: str
    tool_name: str
    decision: Decision
    reason: str
    risk_level: RiskLevel | None
    arguments: dict[str, Any]
    outcome: dict[str, Any] | None = None


@dataclass
class AuditLog:
    _records: list[AuditRecord] = field(default_factory=list)

    def record(
        self,
        *,
        call: ToolCall,
        decision: Decision,
        reason: str,
        risk_level: RiskLevel | None,
        outcome: dict[str, Any] | None = None,
    ) -> AuditRecord:
        record = AuditRecord(
            audit_id=str(uuid4()),
            timestamp_utc=datetime.now(timezone.utc).isoformat(),
            request_id=call.request_id,
            user_id=call.user_id,
            user_role=call.user_role,
            tool_name=call.tool_name,
            decision=decision,
            reason=reason,
            risk_level=risk_level,
            arguments=dict(call.arguments),
            outcome=outcome,
        )
        self._records.append(record)
        return record

    def records(self) -> tuple[AuditRecord, ...]:
        return tuple(self._records)

