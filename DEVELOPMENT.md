# Development

Use a virtual environment and run `python -m pip install -e '.[dev]'` from the repository root. CLI sources live under `apps/cli/src/shadeforge`. Run `ruff check .`, `mypy` and `python -m pytest`. Use mocked provider responses for tests. Build a local wheel with `python -m pip wheel --no-deps --wheel-dir dist .`.

Start with [CONTRIBUTING](CONTRIBUTING.md), read the [architecture](ARCHITECTURE.md) and pick a task tied to the [roadmap](ROADMAP.md). In pull requests, include the measured result and any unverified conditions.

## CLI smoke check

From the repository root, use a clean Python 3.11 virtual environment to
verify the installed entry point:

```sh
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install .
shadeforge --help
```

Help lists `chat`, `review`, `doctor`, and `config` and works before any
provider is configured. Use `shadeforge config --init` to set your provider
and model. `shadeforge doctor` needs that configuration and probes the
provider's health endpoint. For model generation, run `shadeforge chat` or
`shadeforge review <path>` with a model available on the configured provider.
