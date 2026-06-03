# agent-tool-governance-lab

Production-ready offline reference repository for:

**When AI Agents Need Permission Boundaries: Designing Tool-Calling Governance Before Production**

This repository demonstrates one architecture pattern: every agent tool request passes through a
registry, schema validation, role/scope policy, risk classification, approval handling, and
audit logging before any mock executor runs.

## What this proves

- Tool schemas reject malformed arguments before execution.
- Role and scope policy blocks unauthorized tool calls.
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

`Agent request -> Tool registry -> Schema validation -> Role/scope policy -> Risk policy -> Approval gate -> Mock executor -> Audit log`

See:

- [docs/architecture.md](docs/architecture.md)
- [docs/threat-model.md](docs/threat-model.md)
- [docs/tool-permission-matrix.md](docs/tool-permission-matrix.md)

## Article-use guidance

Use this repo to validate technical statements in the article. The article text may be AI-authored
under the updated Andela rules provided by the author, but the human reviewer should still verify
accuracy, tone, code snippets, and final submission formatting before sending.
