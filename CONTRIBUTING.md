# Contributing

Use Python 3.11 or later and install the development dependencies with `python -m pip install -e '.[dev]'`. Run `ruff check .` and `pytest` before submitting a pull request. Describe what changed and include the checks you ran.

Use mocked HTTP responses in tests. Keep review read-only. Any user-facing file write needs a diff and explicit approval. Keep credentials in environment variables and use synthetic values in fixtures.
