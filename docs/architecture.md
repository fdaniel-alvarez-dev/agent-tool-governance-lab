# Architecture

This lab demonstrates a bounded policy wrapper for AI agent tool calls.

```text
Agent request
  -> Trusted ToolRegistry lookup and risk metadata
  -> Static risk policy check
  -> Role/scope authorization
  -> Strict argument validation
  -> ApprovalGate check
  -> Mock executor
  -> AuditLog record
```

## Core components

- `ToolRegistry`: declares the only tools an agent may request.
- `ArgumentSpec`: validates required arguments, primitive types, allowed values, and length limits.
- `ToolPolicy`: makes the final `allow`, `block`, or `approval_required` decision.
- `ApprovalGate`: accepts only explicit approval records tied to the same request id.
- `AuditLog`: records all decisions, including blocked and approval-required calls.

## Boundary decisions

- Tool descriptions are not treated as authorization. Authorization is enforced by role/scope policy.
- Risk is owned by the registered tool spec, not by model-supplied text.
- Disabled destructive tools and unauthorized roles are rejected before payload validation.
- Destructive tools are disabled in this lab even if registered, to prove a hard stop path.
- The executor is a deterministic mock and cannot reach external systems.

## Reviewer checklist

- A malformed request fails before execution.
- A viewer can read logs but cannot request deployment.
- An operator can request a risky worker restart only after approval.
- A blocked or approval-required call still produces an audit record.

