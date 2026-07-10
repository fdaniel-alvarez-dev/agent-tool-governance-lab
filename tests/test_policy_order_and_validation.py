from __future__ import annotations

from typing import Any

import pytest

from agent_tool_governance_lab import ApprovalGate, AuditLog, Decision, ToolCall, ToolPolicy
from agent_tool_governance_lab.models import ToolSpec
from agent_tool_governance_lab.tool_registry import ToolRegistry, build_default_registry


class SyntheticValidationError:
    def __str__(self) -> str:
        return "synthetic object validation error"


def _replace_validator(
    monkeypatch: pytest.MonkeyPatch,
    registry: ToolRegistry,
    errors: list[Any],
) -> None:
    def validate_arguments(_spec: ToolSpec, _arguments: dict[str, object]) -> list[Any]:
        return errors

    monkeypatch.setattr(registry, "validate_arguments", validate_arguments)


def test_string_validation_errors_are_joined_safely(monkeypatch: pytest.MonkeyPatch) -> None:
    registry = build_default_registry()
    _replace_validator(monkeypatch, registry, ["first error", "second error"])
    policy = ToolPolicy(registry, ApprovalGate(), AuditLog())

    result = policy.evaluate_and_execute(
        ToolCall(
            request_id="req-string-errors",
            user_id="viewer-1",
            user_role="viewer",
            tool_name="read_logs",
            arguments={"service": "api", "limit": 1},
        )
    )

    assert result.decision == Decision.BLOCK
    assert result.reason == "first error; second error"
    assert result.execution_result is None


def test_object_validation_errors_are_coerced_to_strings(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    registry = build_default_registry()
    _replace_validator(monkeypatch, registry, [SyntheticValidationError()])
    policy = ToolPolicy(registry, ApprovalGate(), AuditLog())

    result = policy.evaluate_and_execute(
        ToolCall(
            request_id="req-object-errors",
            user_id="viewer-1",
            user_role="viewer",
            tool_name="read_logs",
            arguments={"service": "api", "limit": 1},
        )
    )

    assert result.decision == Decision.BLOCK
    assert result.reason == "synthetic object validation error"
    assert result.execution_result is None


def test_unknown_role_is_rejected_before_payload_validation(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    registry = build_default_registry()

    def validation_must_not_run(_spec: ToolSpec, _arguments: dict[str, object]) -> list[str]:
        raise AssertionError("payload validation ran before authorization")

    monkeypatch.setattr(registry, "validate_arguments", validation_must_not_run)
    policy = ToolPolicy(registry, ApprovalGate(), AuditLog())

    result = policy.evaluate_and_execute(
        ToolCall(
            request_id="req-unknown-role",
            user_id="unknown-1",
            user_role="unknown",
            tool_name="read_logs",
            arguments={"service": "api", "limit": 1, "unexpected": True},
        )
    )

    assert result.decision == Decision.BLOCK
    assert "does not have required scope" in result.reason
    assert result.execution_result is None


def test_destructive_policy_is_enforced_before_authorization_and_validation(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    registry = build_default_registry()

    def validation_must_not_run(_spec: ToolSpec, _arguments: dict[str, object]) -> list[str]:
        raise AssertionError("payload validation ran for a disabled destructive tool")

    monkeypatch.setattr(registry, "validate_arguments", validation_must_not_run)
    policy = ToolPolicy(registry, ApprovalGate(), AuditLog())

    result = policy.evaluate_and_execute(
        ToolCall(
            request_id="req-destructive-first",
            user_id="viewer-1",
            user_role="viewer",
            tool_name="delete_user",
            arguments={"target_user_id": "user-9", "unexpected": True},
        )
    )

    assert result.decision == Decision.BLOCK
    assert result.reason == "destructive tools are disabled in this lab"
    assert result.execution_result is None


def test_mock_executor_is_not_called_for_blocked_request(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from agent_tool_governance_lab import tool_policy

    def executor_must_not_run(_spec: ToolSpec, _arguments: dict[str, Any]) -> dict[str, Any]:
        raise AssertionError("executor ran for a blocked request")

    monkeypatch.setattr(tool_policy, "execute_mock_tool", executor_must_not_run)
    policy = ToolPolicy(build_default_registry(), ApprovalGate(), AuditLog())

    result = policy.evaluate_and_execute(
        ToolCall(
            request_id="req-no-executor-block",
            user_id="viewer-1",
            user_role="viewer",
            tool_name="deploy_request",
            arguments={"service": "api", "version": "1.0", "change_ticket": "CHG-1"},
        )
    )

    assert result.decision == Decision.BLOCK
    assert result.execution_result is None


def test_mock_executor_is_not_called_while_approval_is_pending(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from agent_tool_governance_lab import tool_policy

    def executor_must_not_run(_spec: ToolSpec, _arguments: dict[str, Any]) -> dict[str, Any]:
        raise AssertionError("executor ran before approval")

    monkeypatch.setattr(tool_policy, "execute_mock_tool", executor_must_not_run)
    policy = ToolPolicy(build_default_registry(), ApprovalGate(), AuditLog())

    result = policy.evaluate_and_execute(
        ToolCall(
            request_id="req-no-executor-approval",
            user_id="operator-1",
            user_role="operator",
            tool_name="restart_worker_request",
            arguments={"worker_id": "worker-1", "change_ticket": "CHG-2"},
        )
    )

    assert result.decision == Decision.APPROVAL_REQUIRED
    assert result.execution_result is None
