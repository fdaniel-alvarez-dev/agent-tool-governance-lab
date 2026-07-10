# Validation Report

Status: passed.

Date: 2026-07-09

Branch:

```text
fix/permission-policy-validation-order
```

Runtime:

```bash
python3 --version
# Python 3.13.5
```

Commands run:

```bash
python3 -m pytest -o cache_dir=/tmp/agent-tool-governance-final-pytest-cache
# 14 passed in 0.13s

python3 -m ruff check .
# All checks passed!

python3 -m ruff format --check \
  src/agent_tool_governance_lab/tool_policy.py \
  tests/test_policy_order_and_validation.py
# 2 files already formatted

python3 -m mypy src tests
# Success: no issues found in 12 source files

python3 -m compileall -q src tests
# Completed successfully

PYTHONPATH=src python3 -m agent_tool_governance_lab.demo_agent \
  --scenario examples/allowed_read_only_call.json
# decision: allow

PYTHONPATH=src python3 -m agent_tool_governance_lab.demo_agent \
  --scenario examples/blocked_write_call.json
# decision: block

PYTHONPATH=src python3 -m agent_tool_governance_lab.demo_agent \
  --scenario examples/approval_required_call.json
# decision: approval_required

PYTHONPATH=src python3 -m agent_tool_governance_lab.demo_agent \
  --scenario examples/approved_risky_call.json
# decision: allow
```

Validation coverage added:

- String validation errors remain safely joined.
- Validation error objects are coerced to strings instead of causing `TypeError`.
- Unknown roles are rejected before payload validation.
- Disabled destructive tools are rejected before authorization and payload validation.
- The mock executor is not invoked after a `block` decision.
- The mock executor is not invoked while approval is pending.

Existing coverage retained:

- Unknown roles fail closed.
- Scope violations are blocked.
- Unexpected arguments are blocked.
- Risky actions require approval.
- Approved risky actions reach only the deterministic mock executor.
- Blocked calls are audit logged.

Validation notes:

- The implementation remains offline and deterministic.
- No external APIs, cloud systems, credentials, customer data, or destructive operations are used.
- The repository's validator currently returns `list[str]`; coercion with `str(error)` is a defensive compatibility measure for future validators that may return richer error objects.
- The lab exposes only narrow synthetic validation messages. A production integration should sanitize rich validation errors before returning them to callers.
