# ShadeForge architecture

## Implemented foundation

The root Python distribution packages the CLI from `apps/cli/src`. CLI commands validate settings, collect eligible context, request permission at the relevant boundary, and delegate to adapters. `settings` parses TOML and resolves named environment variables. `repository` owns context selection. `permissions` owns confirmation and destination classification. `writes` owns diff and apply behavior. `providers` owns transport and response decoding. Config and repository content stay local until a user sends a request to the configured provider.

## Planned package boundaries

| Path | Responsibility | Allowed dependencies |
| --- | --- | --- |
| apps/cli, apps/desktop, apps/web | User interfaces and approvals | Public API or SDK, shared UI where relevant |
| apps/api | Local FastAPI service and optional authenticated deployment | Domain services, SQLAlchemy, security |
| packages/ui, packages/sdk | Components, generated clients and extension contracts | Interface types |
| packages/config, packages/security | Settings, validation, capability checks and audit decisions | Standard platform APIs |
| packages/model-providers, packages/context-engine, packages/memory | Adapters, context and persistence | Config, security, local stores |
| packages/agent-engine | Scheduling, limits, task lifecycle and context coordination | Provider/context interfaces, security |
| packages/mcp, packages/skills, packages/plugins | Extension discovery and permission manifests | SDK, security |
| packages/git, packages/terminal | Brokered repository and process operations | Security and explicit approval |
| integrations/shadeguard, integrations/shadeflow, integrations/devhub | Optional product adapters | Documented integration contracts |
| infrastructure, docs, examples, tests, scripts, .github | Delivery and contributor tooling | Public package interfaces in integration tests |

Planned desktop uses Tauri/Rust and React. Web uses Next.js, TypeScript, Tailwind, shadcn/ui, Monaco and xterm.js with Zustand for view state and TanStack Query for remote state. The local API binds loopback and authenticates clients. Optional deployment adds PostgreSQL and may add Redis or pgvector when demonstrated requirements justify them. Use OpenTelemetry with secret-safe fields and explicit export settings. Dependency versions will be selected and audited at each milestone before distribution.

## Execution model

A user request selects bounded context. The broker normalizes any proposed side effect into a typed operation and snapshots the target and content. Approval is bound to the operation digest, workspace, user and expiration. Executors revalidate the snapshot and enforce workspace, time, resource and network limits. Audit records capture outcomes without prompt, source or credentials by default. Git and process tools use structured arguments. Agents have no direct shell or connector access.

See [API and database contracts](docs/CONTRACTS.md) and the [threat model](docs/THREAT_MODEL.md).
