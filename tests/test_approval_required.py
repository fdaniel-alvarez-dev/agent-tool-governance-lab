from agent_tool_governance_lab import AuditLog, Decision, ToolCall, ToolPolicy
from agent_tool_governance_lab.approval_gate import ApprovalGate, ApprovalRecord
from agent_tool_governance_lab.models import ApprovalStatus
from agent_tool_governance_lab.tool_registry import build_default_registry


def test_risky_operator_call_requires_approval() -> None:
    audit_log = AuditLog()
    policy = ToolPolicy(build_default_registry(), ApprovalGate(), audit_log)

    result = policy.evaluate_and_execute(
        ToolCall(
            request_id="req-5",
            user_id="operator-1",
            user_role="operator",
            tool_name="restart_worker_request",
            arguments={"worker_id": "worker-1", "change_ticket": "CHG-2"},
        )
    )

    assert result.decision == Decision.APPROVAL_REQUIRED
    assert result.execution_result is None
    assert result.missing_approval is True


def test_approved_risky_operator_call_executes_mock_request() -> None:
    audit_log = AuditLog()
    approvals = ApprovalGate()
    approvals.add(
        ApprovalRecord(
            approval_id="appr-1",
            request_id="req-6",
            approver_id="lead-1",
            status=ApprovalStatus.APPROVED,
            reason="deterministic test approval",
        )
    )
    policy = ToolPolicy(build_default_registry(), approvals, audit_log)

    result = policy.evaluate_and_execute(
        ToolCall(
            request_id="req-6",
            user_id="operator-1",
            user_role="operator",
            tool_name="restart_worker_request",
            approval_id="appr-1",
            arguments={"worker_id": "worker-1", "change_ticket": "CHG-2"},
        )
    )

    assert result.decision == Decision.ALLOW
    assert result.execution_result is not None
    assert result.execution_result["message"] == "created mock restart request"

