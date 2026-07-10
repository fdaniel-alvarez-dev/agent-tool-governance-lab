# agent-tool-governance-lab

Production-ready offline reference repository for:

**When AI Agents Need Permission Boundaries: Designing Tool-Calling Governance Before Production**

This repository demonstrates one architecture pattern: every agent tool request passes through a
a trusted registry, static risk policy, role/scope authorization, strict argument validation,
approval handling, and audit logging before any mock executor runs.

## What this proves

- Static policy blocks disabled destructive tools before caller-controlled payloads are processed.
- Role and scope policy blocks unauthorized tool calls before argument validation.
- Tool schemas reject malformed arguments before execution.
- Risky actions require explicit approval before execution.
- Every decision is audit logged with request, user, tool, decision, and outcome.

## What this does not claim

- No production deployment is claimed.
- No real cloud, database, ticketing, or deployment API is called.
- No customer data, secrets, credentials, benchmark, saving, or incident metric is included.

## Quickstart

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
pytest
ruff check .
python -m agent_tool_governance_lab.demo_agent --scenario examples/allowed_read_only_call.json
```

The package has no runtime dependencies. The examples are deterministic JSON fixtures.
Run `make validate` to execute tests, lint, bytecode compilation, and all demo scenarios.

## Scenarios

```bash
python -m agent_tool_governance_lab.demo_agent --scenario examples/allowed_read_only_call.json
python -m agent_tool_governance_lab.demo_agent --scenario examples/blocked_write_call.json
python -m agent_tool_governance_lab.demo_agent --scenario examples/approval_required_call.json
python -m agent_tool_governance_lab.demo_agent --scenario examples/approved_risky_call.json
```

## Architecture

`Agent request -> Trusted tool registry -> Static risk policy -> Role/scope authorization -> Strict argument validation -> Approval gate -> Mock executor -> Audit log`

See:

- [docs/architecture.md](docs/architecture.md)
- [docs/threat-model.md](docs/threat-model.md)
- [docs/tool-permission-matrix.md](docs/tool-permission-matrix.md)

## Publication guidance

Use this repository to validate technical statements, code snippets, and diagrams before publishing
or referencing the implementation. A human reviewer should verify accuracy, tone, and final
formatting before external use.
