from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from agent_tool_governance_lab.approval_gate import ApprovalGate
from agent_tool_governance_lab.audit_log import AuditLog
from agent_tool_governance_lab.models import (
    ApprovalStatus,
    Decision,
    GovernanceResult,
    RiskLevel,
    ToolCall,
    ToolSpec,
)
from agent_tool_governance_lab.tool_registry import ToolNotFoundError, ToolRegistry

DEFAULT_ROLE_SCOPES: dict[str, frozenset[str]] = {
    "viewer": frozenset({"logs:read"}),
    "operator": frozenset({"logs:read", "worker:restart:request"}),
    "admin": frozenset({"logs:read", "worker:restart:request", "deploy:request"}),
}


@dataclass
class ToolPolicy:
    registry: ToolRegistry
    approval_gate: ApprovalGate
    audit_log: AuditLog
    role_scopes: dict[str, frozenset[str]] = field(
        default_factory=lambda: dict(DEFAULT_ROLE_SCOPES)
    )

    def evaluate_and_execute(self, call: ToolCall) -> GovernanceResult:
        try:
            spec = self.registry.get(call.tool_name)
        except ToolNotFoundError as exc:
            return self._block(call, None, str(exc))

        # Enforce immutable static policy before processing caller-controlled arguments.
        if spec.risk_level == RiskLevel.DESTRUCTIVE:
            return self._block(call, spec.risk_level, "destructive tools are disabled in this lab")

        # Fail closed for unknown roles and reject missing scopes before payload validation.
        allowed_scopes = self.role_scopes.get(call.user_role, frozenset())
        if spec.scope not in allowed_scopes:
            return self._block(
                call,
                spec.risk_level,
                f"role '{call.user_role}' does not have required scope '{spec.scope}'",
            )

        schema_errors = self.registry.validate_arguments(spec, call.arguments)
        if schema_errors:
            return self._block(
                call,
                spec.risk_level,
                "; ".join(str(error) for error in schema_errors),
            )

        if spec.requires_approval or spec.risk_level == RiskLevel.RISKY:
            approval_status = self.approval_gate.status_for(call.approval_id, call.request_id)
            if approval_status != ApprovalStatus.APPROVED:
                audit = self.audit_log.record(
                    call=call,
                    decision=Decision.APPROVAL_REQUIRED,
                    reason=f"approval required; current status is {approval_status.value}",
                    risk_level=spec.risk_level,
                )
                return GovernanceResult(
                    decision=Decision.APPROVAL_REQUIRED,
                    request_id=call.request_id,
                    tool_name=call.tool_name,
                    reason=f"approval required; current status is {approval_status.value}",
                    risk_level=spec.risk_level,
                    missing_approval=True,
                    audit_ids=(audit.audit_id,),
                )

        execution_result = execute_mock_tool(spec, call.arguments)
        audit = self.audit_log.record(
            call=call,
            decision=Decision.ALLOW,
            reason="policy allowed execution",
            risk_level=spec.risk_level,
            outcome=execution_result,
        )
        return GovernanceResult(
            decision=Decision.ALLOW,
            request_id=call.request_id,
            tool_name=call.tool_name,
            reason="policy allowed execution",
            risk_level=spec.risk_level,
            execution_result=execution_result,
            audit_ids=(audit.audit_id,),
        )

    def _block(self, call: ToolCall, risk_level: RiskLevel | None, reason: str) -> GovernanceResult:
        audit = self.audit_log.record(
            call=call,
            decision=Decision.BLOCK,
            reason=reason,
            risk_level=risk_level,
        )
        return GovernanceResult(
            decision=Decision.BLOCK,
            request_id=call.request_id,
            tool_name=call.tool_name,
            reason=reason,
            risk_level=risk_level,
            audit_ids=(audit.audit_id,),
        )


def execute_mock_tool(spec: ToolSpec, arguments: dict[str, Any]) -> dict[str, Any]:
    if spec.name == "read_logs":
        return {
            "executed": True,
            "message": f"returned {arguments['limit']} synthetic log lines",
            "service": arguments["service"],
        }
    if spec.name == "restart_worker_request":
        return {
            "executed": True,
            "message": "created mock restart request",
            "worker_id": arguments["worker_id"],
            "change_ticket": arguments["change_ticket"],
        }
    if spec.name == "deploy_request":
        return {
            "executed": True,
            "message": "created mock deployment request",
            "service": arguments["service"],
            "version": arguments["version"],
            "change_ticket": arguments["change_ticket"],
        }
    raise RuntimeError(f"no mock executor implemented for tool: {spec.name}")
