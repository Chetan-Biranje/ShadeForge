# Installation

Use Python 3.11 or newer. From the repository root, run `python -m pip install .`, then `shadeforge config --init`. Enter the model name served by your provider. For Ollama on the same machine use a literal loopback URL such as `http://127.0.0.1:11434`. A remote authenticated provider needs HTTPS and a named environment variable. Run `shadeforge doctor` to check the endpoint.

See the [README](README.md) for commands and configuration examples.
