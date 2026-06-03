from __future__ import annotations

import argparse
import json
from dataclasses import asdict
from pathlib import Path
from typing import Any

from agent_tool_governance_lab.approval_gate import build_approval_gate_from_payload
from agent_tool_governance_lab.audit_log import AuditLog
from agent_tool_governance_lab.models import ToolCall
from agent_tool_governance_lab.tool_policy import ToolPolicy
from agent_tool_governance_lab.tool_registry import build_default_registry


def load_tool_call(payload: dict[str, Any]) -> ToolCall:
    raw_call = payload.get("tool_call")
    if not isinstance(raw_call, dict):
        raise ValueError("scenario must contain object field 'tool_call'")
    raw_arguments = raw_call.get("arguments", {})
    if not isinstance(raw_arguments, dict):
        raise ValueError("'tool_call.arguments' must be an object")
    return ToolCall(
        request_id=str(raw_call["request_id"]),
        user_id=str(raw_call["user_id"]),
        user_role=str(raw_call["user_role"]),
        tool_name=str(raw_call["tool_name"]),
        arguments=raw_arguments,
        reason=str(raw_call.get("reason", "")),
        approval_id=(
            str(raw_call["approval_id"]) if raw_call.get("approval_id") is not None else None
        ),
    )


def run_scenario(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    call = load_tool_call(payload)
    audit_log = AuditLog()
    policy = ToolPolicy(
        registry=build_default_registry(),
        approval_gate=build_approval_gate_from_payload(payload),
        audit_log=audit_log,
    )
    result = policy.evaluate_and_execute(call)
    return {
        "decision": result.decision.value,
        "request_id": result.request_id,
        "tool_name": result.tool_name,
        "reason": result.reason,
        "risk_level": result.risk_level.value if result.risk_level is not None else None,
        "execution_result": result.execution_result,
        "audit_log": [
            {
                **asdict(record),
                "decision": record.decision.value,
                "risk_level": record.risk_level.value if record.risk_level is not None else None,
            }
            for record in audit_log.records()
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Run a deterministic tool-governance scenario.")
    parser.add_argument("--scenario", required=True, type=Path, help="Path to a JSON scenario.")
    args = parser.parse_args()
    print(json.dumps(run_scenario(args.scenario), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()

