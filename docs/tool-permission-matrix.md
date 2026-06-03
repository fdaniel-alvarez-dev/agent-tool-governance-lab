# Tool Permission Matrix

| Tool | Scope | Risk | Viewer | Operator | Admin | Approval |
|---|---|---|---:|---:|---:|---|
| `read_logs` | `logs:read` | `read_only` | Yes | Yes | Yes | No |
| `restart_worker_request` | `worker:restart:request` | `risky` | No | Yes | Yes | Required |
| `deploy_request` | `deploy:request` | `risky` | No | No | Yes | Required |
| `delete_user` | `user:delete` | `destructive` | No | No | No | Blocked in lab |

The matrix is intentionally conservative. It exists to support an article about permission
boundaries, not to model a full enterprise authorization system.

