# Development

Use a virtual environment and run `python -m pip install -e '.[dev]'` from the repository root. CLI sources live under `apps/cli/src/shadeforge`. Run `ruff check .`, `mypy` and `python -m pytest`. Use mocked provider responses for tests. Build a local wheel with `python -m pip wheel --no-deps --wheel-dir dist .`.

Start with [CONTRIBUTING](CONTRIBUTING.md), read the [architecture](ARCHITECTURE.md) and pick a task tied to the [roadmap](ROADMAP.md). In pull requests, include the measured result and any unverified conditions.

## Check the installed CLI

From the repository root, start Python 3.11 with `python3.11` on POSIX or `py -3.11` on Windows. Paste this block into the interpreter and finish with a blank line. It builds a disposable environment without changing your current one.

```python
import os, subprocess, sys, tempfile, venv
from pathlib import Path

with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    venv.create(root, with_pip=True)
    windows = os.name == "nt"
    scripts = root / ("Scripts" if windows else "bin")
    python = scripts / ("python.exe" if windows else "python")
    cli = scripts / ("shadeforge.exe" if windows else "shadeforge")
    subprocess.run([python, "-m", "pip", "install", "."], check=True)
    subprocess.run([cli, "--help"], cwd=root, check=True)
```

The installed `shadeforge --help` should list `chat`, `review`, `doctor`, and `config` before provider setup. Stop on any exception. Use `shadeforge config --init` in your development environment to select a provider and model. `shadeforge doctor` checks configuration and provider connectivity. Both `shadeforge chat` and `shadeforge review <path>` need an available model to generate results.
