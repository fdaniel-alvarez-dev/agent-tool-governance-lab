# Validation Report

Status: passed.

Date: 2026-06-03

Runtime:

```bash
python3 --version
# Python 3.12.x in the local Codex workspace
```

Commands run:

```bash
python3 -m pytest -o cache_dir=/tmp/agent-tool-governance-lab-pytest-cache
# 8 passed in 0.21s

python3 -m ruff check .
# All checks passed!

python3 -m compileall src tests
# src/ and tests/ compiled successfully

PYTHONPATH=src python3 -m agent_tool_governance_lab.demo_agent --scenario examples/allowed_read_only_call.json
# decision: allow

PYTHONPATH=src python3 -m agent_tool_governance_lab.demo_agent --scenario examples/blocked_write_call.json
# decision: block

PYTHONPATH=src python3 -m agent_tool_governance_lab.demo_agent --scenario examples/approval_required_call.json
# decision: approval_required

PYTHONPATH=src python3 -m agent_tool_governance_lab.demo_agent --scenario examples/approved_risky_call.json
# decision: allow

python3 -m mypy src tests
# not run: mypy is not installed in this workspace
```

Validation notes:

- The demo is offline and deterministic.
- No external APIs, cloud systems, credentials, customer data, or destructive operations are used.
- Risky tool calls require approval before mock execution.
- Blocked and approval-required decisions are audit logged.
- The first `pytest` run passed but emitted a cache warning because this filesystem could not create
  `.pytest_cache`; the final pytest command used `/tmp` for cache and passed cleanly.
