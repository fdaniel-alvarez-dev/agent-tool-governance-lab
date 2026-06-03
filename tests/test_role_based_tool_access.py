from agent_tool_governance_lab import ApprovalGate, AuditLog, Decision, ToolCall, ToolPolicy
from agent_tool_governance_lab.tool_registry import build_default_registry


def test_viewer_can_execute_read_only_tool() -> None:
    audit_log = AuditLog()
    policy = ToolPolicy(build_default_registry(), ApprovalGate(), audit_log)

    result = policy.evaluate_and_execute(
        ToolCall(
            request_id="req-1",
            user_id="user-1",
            user_role="viewer",
            tool_name="read_logs",
            arguments={"service": "api", "limit": 3},
        )
    )

    assert result.decision == Decision.ALLOW
    assert result.execution_result is not None
    assert result.execution_result["executed"] is True
    assert len(audit_log.records()) == 1


def test_unexpected_argument_is_blocked_before_execution() -> None:
    audit_log = AuditLog()
    policy = ToolPolicy(build_default_registry(), ApprovalGate(), audit_log)

    result = policy.evaluate_and_execute(
        ToolCall(
            request_id="req-2",
            user_id="user-1",
            user_role="viewer",
            tool_name="read_logs",
            arguments={"service": "api", "limit": 3, "write": True},
        )
    )

    assert result.decision == Decision.BLOCK
    assert result.execution_result is None
    assert "unexpected arguments" in result.reason

