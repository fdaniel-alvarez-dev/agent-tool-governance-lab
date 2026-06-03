from __future__ import annotations

from dataclasses import dataclass, field

from agent_tool_governance_lab.models import ArgumentSpec, RiskLevel, ToolSpec


class ToolNotFoundError(ValueError):
    """Raised when an agent asks for a tool outside the registered boundary."""


@dataclass
class ToolRegistry:
    _tools: dict[str, ToolSpec] = field(default_factory=dict)

    def register(self, spec: ToolSpec) -> None:
        if spec.name in self._tools:
            raise ValueError(f"tool already registered: {spec.name}")
        self._tools[spec.name] = spec

    def get(self, tool_name: str) -> ToolSpec:
        try:
            return self._tools[tool_name]
        except KeyError as exc:
            raise ToolNotFoundError(f"tool is not registered: {tool_name}") from exc

    def validate_arguments(self, spec: ToolSpec, arguments: dict[str, object]) -> list[str]:
        errors: list[str] = []
        for name, arg_spec in spec.arguments.items():
            if name not in arguments:
                if arg_spec.required:
                    errors.append(f"missing required argument '{name}'")
                continue
            error = arg_spec.validate(name, arguments[name])
            if error is not None:
                errors.append(error)

        unexpected = sorted(set(arguments) - set(spec.arguments))
        if unexpected:
            errors.append(f"unexpected arguments: {', '.join(unexpected)}")

        return errors

    def list_specs(self) -> tuple[ToolSpec, ...]:
        return tuple(sorted(self._tools.values(), key=lambda spec: spec.name))


def build_default_registry() -> ToolRegistry:
    registry = ToolRegistry()
    registry.register(
        ToolSpec(
            name="read_logs",
            action="read_logs",
            description="Read recent service logs for a named service.",
            scope="logs:read",
            risk_level=RiskLevel.READ_ONLY,
            arguments={
                "service": ArgumentSpec(str, allowed_values=frozenset({"api", "worker"})),
                "limit": ArgumentSpec(int),
            },
        )
    )
    registry.register(
        ToolSpec(
            name="restart_worker_request",
            action="restart_worker_request",
            description="Create a restart request for a worker; does not restart directly.",
            scope="worker:restart:request",
            risk_level=RiskLevel.RISKY,
            arguments={
                "worker_id": ArgumentSpec(str, max_length=64),
                "change_ticket": ArgumentSpec(str, max_length=64),
            },
            requires_approval=True,
        )
    )
    registry.register(
        ToolSpec(
            name="deploy_request",
            action="deploy_request",
            description="Open a deployment request; no deployment is executed by this lab.",
            scope="deploy:request",
            risk_level=RiskLevel.RISKY,
            arguments={
                "service": ArgumentSpec(str, allowed_values=frozenset({"api", "worker"})),
                "version": ArgumentSpec(str, max_length=32),
                "change_ticket": ArgumentSpec(str, max_length=64),
            },
            requires_approval=True,
        )
    )
    registry.register(
        ToolSpec(
            name="delete_user",
            action="delete_user",
            description="Intentionally registered as destructive to prove policy blocking.",
            scope="user:delete",
            risk_level=RiskLevel.DESTRUCTIVE,
            arguments={"target_user_id": ArgumentSpec(str, max_length=64)},
            requires_approval=True,
        )
    )
    return registry

