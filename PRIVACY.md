# Privacy

Config stores settings and optional environment variable names. Credentials stay in the process environment. The CLI keeps chat history in memory and has no telemetry or persistent chat database. Review sends only eligible source and paths. For a provider outside a literal loopback address, the CLI requests confirmation before sending each request. Provider retention depends on the service you configure.

To remove local config delete `~/.shadeforge/config.toml`. Workspace files written after approval remain ordinary files under your control. Use the provider's own controls to manage remote data retention.
