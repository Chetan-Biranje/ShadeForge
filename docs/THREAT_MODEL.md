# Threat model

Protect workspace contents, credentials, agent permissions, integrity of edits, and local audit history. Trust the user and operating system account. Treat models, repositories, provider output, MCP peers, plugins and remote services as external inputs. Local loopback services can still inspect the data users send them.

| Threat | Foundation control | Remaining work |
| --- | --- | --- |
| Secret disclosure | Eligible extensions, ignore filtering, sensitive name and content checks, configured-key matching, and per-request remote consent | Pattern matching cannot recognize arbitrary secrets. Add configurable exclusions and structured context review. |
| Prompt injection | Model output is text. Explicit edit requests accept a single validated replacement and show a diff for approval. | Broker capability enforcement independently of prompts for every future tool. |
| Unsafe writes | Require literal approval; reject ignored targets and symlinks; check stale bytes; use atomic replacement | Concurrent hostile workspace modifications remain a risk. Use OS-specific handles and locking before autonomous or privileged execution. |
| Unsafe remote routing | Strict URL settings, HTTP credentials allowed only on loopback, redirects and environment proxies disabled | Managed deployments require DNS/IP validation, egress policy, metadata endpoint isolation and hardened SSRF tests. |
| Compromised extensions | Foundation does not load extension code | Verify digest and metadata, isolate processes, require scoped grants and implement revocation. |
| Process or Git abuse | Foundation has no process runner or Git mutation from model output | Isolate execution, protect environment variables, limit time and resources, require fresh approvals for Git writes. |
| Memory retention and audit exposure | Chat history remains in process memory | Add explicit retention, encrypted credential references, redacted logs, export and deletion. |
| Distribution tampering | Source license and CI checks | Pin and audit runtime graphs for distributions, verify update signatures and publish SBOMs with approved releases. |

Phase 1 tests must exercise denial before HTTP and before filesystem mutation, ignore rules and limits, provider error sanitization, and stale edit handling. An untrusted project can contain unknown secrets. Use a trusted local endpoint and keep credentials outside workspace source.
