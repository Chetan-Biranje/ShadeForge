# API and data contracts

These are design contracts for v0.2 onward. Phase 1 uses the local TOML file and in-memory chat history.

## SQLite schema

All primary keys are opaque UUID strings. Timestamps are UTC and foreign keys are enabled. Workspace-scoped rows use workspace foreign keys, and workspace deletion cascades after explicit review.

| Table | Columns and constraints |
| --- | --- |
| workspaces | id PK, canonical_root unique, display_name, created_at, last_opened_at |
| sessions | id PK, workspace_id FK, title, provider_profile_id FK nullable, retention_until, created_at |
| messages | id PK, session_id FK, ordinal, role, body, created_at, unique(session_id, ordinal) |
| provider_profiles | id PK, name unique, adapter, base_url, model, credential_reference nullable, capability_json |
| tasks | id PK, workspace_id FK, parent_id nullable FK, role, state, criteria_json, attempt, created_at, updated_at |
| task_edges | task_id FK, depends_on_id FK, composite PK, reject self edges and cycles transactionally |
| operations | id PK, workspace_id FK, task_id nullable FK, kind, target_digest, state, created_at |
| approvals | id PK, operation_id FK, actor, digest, state, expires_at, consumed_at nullable |
| context_documents | id PK, workspace_id FK, relative_path, content_digest, indexed_at, unique(workspace_id, relative_path) |
| memory_items | id PK, workspace_id FK, kind, body, created_at, retention_until |
| extensions | id PK, workspace_id nullable FK, kind, name, version, checksum, permissions_json, enabled |
| audit_events | id PK, workspace_id nullable FK, operation_id nullable FK, actor, action, outcome, occurred_at, metadata_json |

Index task state, audit time, retention timestamps and workspace/parent lookups. Use SQLite FTS for opt-in searchable content. Keep raw credentials in the OS keychain. Apply versioned migrations. Purge indexes and local blobs with their source rows.

## HTTP and events

Use JSON over HTTP under `/v1`, opaque identifiers, loopback authentication, workspace-scoped authorization and bounded request bodies. Mutating requests accept an idempotency key. Errors return `{error: {code, message, request_id}}`. Use 409 for stale revisions, 403 for denied actions and 422 for invalid input. Paginated reads return `{items, next_cursor}`.

| Method and route | Request and response |
| --- | --- |
| GET /v1/health | Service status and API version |
| GET, POST /v1/workspaces | List workspaces or validate and register a local root |
| GET /v1/workspaces/{id}/context | Query eligible paths, symbols and content digests |
| POST /v1/workspaces/{id}/sessions | Create session with provider profile |
| POST /v1/sessions/{id}/messages | Submit text and permitted context IDs, return request ID and event URL |
| GET, POST /v1/workspaces/{id}/tasks | List or create planned tasks with acceptance criteria and dependencies |
| POST /v1/tasks/{id}/cancel | Request cooperative cancellation |
| GET /v1/operations/{id} | Show normalized diff, command or destination with digest and revision |
| POST /v1/operations/{id}/decision | Submit approve or deny with current digest |
| GET /v1/events | SSE with monotonic sequence, resume cursor, task/request ID and typed event |
| GET, POST /v1/providers | List safe metadata or register a config with credential reference |
| GET, POST /v1/workspaces/{id}/extensions | List or propose scoped extension registration |
| GET, DELETE /v1/workspaces/{id}/memory/{item_id} | Read or request deletion of explicit memory item |
| GET /v1/workspaces/{id}/audit | Read redacted approval and execution records |

A decision authorizes a single current operation. Digest mismatches, replay and expired approvals fail before execution. Clients can resume from the last event ID and reconcile task state on reconnect.
