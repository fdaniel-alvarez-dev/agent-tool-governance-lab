from agent_tool_governance_lab import ApprovalGate, AuditLog, Decision, ToolCall, ToolPolicy
from agent_tool_governance_lab.tool_registry import build_default_registry


def test_blocked_call_is_audited() -> None:
    audit_log = AuditLog()
    policy = ToolPolicy(build_default_registry(), ApprovalGate(), audit_log)

    result = policy.evaluate_and_execute(
        ToolCall(
            request_id="req-7",
            user_id="user-3",
            user_role="unknown",
            tool_name="read_logs",
            arguments={"service": "api", "limit": 1},
        )
    )

    records = audit_log.records()
    assert result.decision == Decision.BLOCK
    assert len(records) == 1
    assert records[0].request_id == "req-7"
    assert records[0].decision == Decision.BLOCK


def test_audit_record_copies_arguments() -> None:
    audit_log = AuditLog()
    policy = ToolPolicy(build_default_registry(), ApprovalGate(), audit_log)
    arguments = {"service": "api", "limit": 1}

    policy.evaluate_and_execute(
        ToolCall(
            request_id="req-8",
            user_id="user-4",
            user_role="viewer",
            tool_name="read_logs",
            arguments=arguments,
        )
    )
    arguments["service"] = "worker"

    assert audit_log.records()[0].arguments["service"] == "api"

