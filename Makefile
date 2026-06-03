.PHONY: test lint compile demo validate

test:
	python3 -m pytest -o cache_dir=/tmp/agent-tool-governance-lab-pytest-cache

lint:
	python3 -m ruff check .

compile:
	python3 -m compileall src tests

demo:
	PYTHONPATH=src python3 -m agent_tool_governance_lab.demo_agent --scenario examples/allowed_read_only_call.json
	PYTHONPATH=src python3 -m agent_tool_governance_lab.demo_agent --scenario examples/blocked_write_call.json
	PYTHONPATH=src python3 -m agent_tool_governance_lab.demo_agent --scenario examples/approval_required_call.json
	PYTHONPATH=src python3 -m agent_tool_governance_lab.demo_agent --scenario examples/approved_risky_call.json

validate: test lint compile demo

