# Security Policy

This repository is an offline reference implementation. It must not contain
secrets, customer data, live service endpoints, credentials, or destructive
commands.

## Supported Scope

- Deterministic fixtures under `examples/`.
- Mock executors only.
- Local validation through `make validate`.

## Reporting

Before publishing, route security concerns through the repository maintainer.
If a real endpoint, credential, customer identifier, or destructive command is
introduced, remove it before merging or publishing.

