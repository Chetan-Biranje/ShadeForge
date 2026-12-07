# Working on ShadeForge

Keep milestone scope aligned with ROADMAP.md. Preserve the installation path and the CLI's existing commands. Keep file writes approval-gated, model content untrusted and review read-only. Only send eligible workspace context after the applicable destination approval.

Run `ruff check .`, `mypy` and `python -m pytest` at each implementation step. Record observed output. Keep source, credentials and private file paths out of logs and fixtures.
