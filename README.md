# ShadeForge

ShadeForge v0.1 is a local-first AI coding assistant CLI for Python 3.11 and later. Run it with local Ollama or point it at an OpenAI-compatible endpoint you trust.

## Quick start

```sh
python -m pip install .
shadeforge --help
shadeforge config --init
shadeforge doctor
```

Run `shadeforge config` to show the config path. The `--init` option previews a TOML diff and creates `~/.shadeforge/config.toml` after you type lowercase `y`. To change an existing config, edit it directly.

For Ollama, set `provider = "ollama"`, use the default URL `http://127.0.0.1:11434`, and enter the name of a model installed in Ollama. For an OpenAI-compatible server, use its API base URL, for example:

```toml
provider = "openai"
base_url = "http://127.0.0.1:8080/v1"
model = "replace-with-your-configured-model"
api_key_env = "SHADEFORGE_API_KEY"
```

Set the named environment variable before running ShadeForge. Omit `api_key_env` for an endpoint that requires no authentication. Use HTTPS for remote endpoints. Endpoints outside a literal loopback IP require confirmation before each request. The OpenAI-compatible adapter uses `POST /chat/completions` and probes `GET /models`. Ollama uses `POST /api/chat` and probes `GET /api/tags`. A successful probe confirms an HTTP response from the health endpoint. Generation depends on the chosen model and server.

## Use

| Command | Behavior |
| --- | --- |
| `shadeforge chat` | Opens a chat whose history stays in memory. Enter `/exit` to leave. |
| `shadeforge review <path>` | Sends eligible UTF-8 source and documentation to the configured provider for a read-only review. |
| `shadeforge doctor` | Validates config, checks the configured key variable if present, and probes the provider. |
| `shadeforge config` | Shows the config path. Pass `--init` to propose a new config. |

From `chat`, enter `/edit path/to/file.py` and describe your change to request a complete file replacement. Paths are relative to the current working directory. The parent directory must already exist. Review the unified diff and type lowercase `y` to apply it. ShadeForge does not execute shell commands or model output.

Repository review applies root and nested `.gitignore` rules to tracked and untracked files alike. It skips symlinks, sensitive filenames, recognized credential patterns, and files outside its supported source and documentation extensions. It skips files over 32 KiB and stops before sending a review larger than 128 KiB of paths and source. For a remote endpoint, selected source and prompts leave your machine. Credential scanning catches common formats. Keep secrets out of source and prompts, and use local Ollama for sensitive projects.

## Develop

```sh
python -m pip install -e '.[dev]'
ruff check .
mypy
pytest
```

Licensed under Apache 2.0.

## Project docs

See [architecture](ARCHITECTURE.md), [product requirements](docs/PRD.md), [threat model](docs/THREAT_MODEL.md), [privacy](PRIVACY.md), and the [development guide](DEVELOPMENT.md).

The [desktop workspace](apps/desktop/README.md) is in development. It supports opening and previewing local project files.

## First contribution

See [CONTRIBUTING.md](CONTRIBUTING.md) for the contribution workflow. Start with [this documentation issue](https://github.com/Chetan-Biranje/ShadeForge/issues/3).

## AI assistance

AI tools may assist with work in this repository. Contributors should review and verify AI-assisted changes before submitting them.
