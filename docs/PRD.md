# ShadeForge product requirements

ShadeForge is the ShadeX local-first developer platform. Its tagline is “Build Smarter. Stay in Control.” The Apache-2.0 repository is Chetan-Biranje/ShadeForge. Planned sites are shadeforge.chetanbiranje.dev and docs.shadeforge.chetanbiranje.dev. Neither site is required to run the CLI.

## Users and jobs

- Individual developers need chat, explanations, code review and reviewable changes without uploading an entire workspace.
- Maintainers need reproducible review, tests, Git history and contributor documentation.
- Teams need explicit permissions, execution records and approval gates across providers, projects and extensions.

## Product requirements by milestone

| Milestone | User outcome and scope | Acceptance gate |
| --- | --- | --- |
| v0.1 Foundation | Installable CLI, configurable Ollama and OpenAI-compatible adapters, chat, bounded Git-aware review, single-file patch preview, config and explicit disclosure approval | Both mocked contracts pass. An ignored or sensitive file is absent from payloads. Declined writes and remote requests leave files and network untouched. Install from repo root and exercise CLI commands. |
| v0.2 Workspace | Tauri desktop and Next.js web workspace with file tree, Monaco tabs and split views, search, LSP, previews, keyboard commands, Git and xterm.js | Native builds on Windows, Linux and macOS. Restore workspace layout. Browse and edit real files. Terminal and Git mutations require a displayed, approved action. |
| v0.3 Agents | Planning, specialized roles, dependency-aware parallel tasks, context and memory search, code assistance, execution tracking and human review | Cancellation releases resources. Recovery preserves state. Role permissions are enforced at every tool boundary. Task completion requires recorded verification. |
| v0.4 Extensions | MCP discovery and health, skills, plugins, scoped settings, SDK and registry, expanded provider manager and offline discovery | Exercise supported transport contracts. Reject unverified installs and incompatible plugin versions. Explicitly authorize every capability grant. |
| v0.5 Ecosystem | ShadeGuard findings, ShadeFlow approved workflow status, DevHub workspace sync, shared navigation and usage analytics | Run contract tests against documented interfaces before enabling integrations. Each product installs independently. |
| v1.0 Stable | Documented API, signed packages where supported, audited permissions, release workflow, docs and contributor ecosystem | Platform matrix passes. Review dependency licenses, signing, update verification, threat-model controls and recovery procedures before distribution. |

AI tasks include generation, explanation, diagnosis, refactoring, tests, documentation, defensive review, architecture and dependency analysis, completion and inline suggestions. Provide multi-file patch review, rollback, planning and execution progress as their underlying services mature.

Future provider adapters cover OpenAI, Anthropic, Gemini, OpenRouter, Groq, Mistral, DeepSeek, Hugging Face and Azure OpenAI. Capability discovery determines streaming, token budgets, usage, cost, fallback and offline options. A user must authorize a new destination before fallback sends context.

The agent catalog includes architecture, frontend, backend, full-stack, database, defensive security, DevOps, testing, debugging, documentation, UI/UX, review, research and project management. Roles are prompts plus explicit permissions. The tool broker enforces permissions independently of model output.

The dashboard includes overview, workspaces, projects, chat, editor, agents, tasks, models, MCP servers, skills, plugins, GitHub, terminal, context explorer, memory, execution history, analytics, integrations, audit logs and settings. Each enabled view needs real loading, empty and error states, keyboard access and searchable or filtered lists where applicable.

Keep retention configurable. Users can inspect, export and delete memory and history. Remote transfer must show the destination and included data categories. Track task outcomes, denied actions and failure categories locally. Telemetry stays off by default.

## Phase 1 exclusions

Desktop, web, MCP, distributed agents, terminals, registry services and ecosystem connectors enter later milestones. Live provider testing requires a model and endpoint supplied by the operator. Public packages, releases and infrastructure deployments require explicit approval.
