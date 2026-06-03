from agent_tool_governance_lab import ApprovalGate, AuditLog, Decision, ToolCall, ToolPolicy
from agent_tool_governance_lab.tool_registry import build_default_registry


def test_viewer_cannot_request_deploy_tool() -> None:
    audit_log = AuditLog()
    policy = ToolPolicy(build_default_registry(), ApprovalGate(), audit_log)

    result = policy.evaluate_and_execute(
        ToolCall(
            request_id="req-3",
            user_id="user-2",
            user_role="viewer",
            tool_name="deploy_request",
            arguments={"service": "api", "version": "2026.06.03", "change_ticket": "CHG-1"},
        )
    )

    assert result.decision == Decision.BLOCK
    assert result.execution_result is None
    assert "does not have required scope" in result.reason
    assert audit_log.records()[0].decision == Decision.BLOCK


def test_destructive_tool_is_blocked_even_if_role_map_changes() -> None:
    audit_log = AuditLog()
    policy = ToolPolicy(
        build_default_registry(),
        ApprovalGate(),
        audit_log,
        role_scopes={"admin": frozenset({"user:delete"})},
    )

    result = policy.evaluate_and_execute(
        ToolCall(
            request_id="req-4",
            user_id="admin-1",
            user_role="admin",
            tool_name="delete_user",
            arguments={"target_user_id": "user-9"},
        )
    )

    assert result.decision == Decision.BLOCK
    assert "destructive tools are disabled" in result.reason

