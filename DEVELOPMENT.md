# Development

Use a virtual environment and run `python -m pip install -e '.[dev]'` from the repository root. CLI sources live under `apps/cli/src/shadeforge`. Run `ruff check .`, `mypy` and `python -m pytest`. Use mocked provider responses for tests. Build a local wheel with `python -m pip wheel --no-deps --wheel-dir dist .`.

Start with [CONTRIBUTING](CONTRIBUTING.md), read the [architecture](ARCHITECTURE.md) and pick a task tied to the [roadmap](ROADMAP.md). In pull requests, include the measured result and any unverified conditions.
