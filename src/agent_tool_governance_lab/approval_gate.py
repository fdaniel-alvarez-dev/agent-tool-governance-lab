from __future__ import annotations

from dataclasses import dataclass, field

from agent_tool_governance_lab.models import ApprovalStatus


@dataclass(frozen=True)
class ApprovalRecord:
    approval_id: str
    request_id: str
    approver_id: str
    status: ApprovalStatus
    reason: str


@dataclass
class ApprovalGate:
    _approvals: dict[str, ApprovalRecord] = field(default_factory=dict)

    def add(self, record: ApprovalRecord) -> None:
        if record.approval_id in self._approvals:
            raise ValueError(f"approval already exists: {record.approval_id}")
        self._approvals[record.approval_id] = record

    def status_for(self, approval_id: str | None, request_id: str) -> ApprovalStatus:
        if approval_id is None:
            return ApprovalStatus.NOT_REQUESTED
        record = self._approvals.get(approval_id)
        if record is None or record.request_id != request_id:
            return ApprovalStatus.PENDING
        return record.status


def build_approval_gate_from_payload(payload: dict[str, object]) -> ApprovalGate:
    gate = ApprovalGate()
    raw_approvals = payload.get("approvals", [])
    if not isinstance(raw_approvals, list):
        raise ValueError("'approvals' must be a list when present")

    for item in raw_approvals:
        if not isinstance(item, dict):
            raise ValueError("each approval must be an object")
        status = ApprovalStatus(str(item["status"]))
        gate.add(
            ApprovalRecord(
                approval_id=str(item["approval_id"]),
                request_id=str(item["request_id"]),
                approver_id=str(item["approver_id"]),
                status=status,
                reason=str(item.get("reason", "")),
            )
        )
    return gate

