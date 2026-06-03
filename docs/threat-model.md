# Threat Model

## In scope

- Over-permissive roles.
- Unregistered tool names.
- Malformed or unexpected tool arguments.
- Risky write actions attempted without approval.
- Audit gaps for blocked and allowed calls.

## Out of scope

- Real cloud IAM.
- Network authorization.
- Prompt injection detection.
- Secrets management.
- Persistent audit storage.
- Compliance certification.

## Main risks shown by the lab

| Risk | Control in this lab |
|---|---|
| Agent requests an unknown tool | Registry lookup blocks it |
| Agent passes malformed arguments | Schema validation blocks it |
| User role lacks permission | Role/scope policy blocks it |
| Risky call lacks approval | Approval gate returns `approval_required` |
| Destructive call is requested | Policy blocks destructive tools |
| Unsafe call disappears silently | Audit log records the decision |

## Editorial note

Any external claim beyond these controls should be backed by official documentation, runnable code,
or the reviewer's own verifiable experience before publication.
