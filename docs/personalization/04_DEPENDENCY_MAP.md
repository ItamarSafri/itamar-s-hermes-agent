# Dependency and coupling map

Read arrows as caller → dependency. Source and config names refer to the assessed checkout. Where a removal is conditional, the validation column is part of the evidence required before proceeding.

```mermaid
flowchart TD
  Channels[Adapters and optional API] --> Runtime[Turn admission and AIAgent]
  Clients[CLI browser Desktop and ACP] --> Runtime
  Runtime --> Model[Resolver and transports]
  Runtime --> Tools[Model tools and registry]
  Runtime --> Memory[Memory and context]
  Runtime --> State[Profile persistence and authority]
  Tools --> MCP[MCP and external systems]
  Plugins[Manifest discovery and plugin context] --> Channels
  Plugins --> Tools
  Plugins --> Model
  Plugins --> Memory
  Jobs[Cron and idle tasks] --> Runtime
  Jobs --> State
  Wiki[Official Memory Wiki] --> State
  Wiki --> Clients
```

| Candidate | Direct dependencies and discovery | Reverse dependencies, shared infrastructure and verification |
| --- | --- | --- |
| Unused channels | `plugins/platforms/*/plugin.yaml` and adapter factories, `gateway/config_loader.py`, platform flags/tokens, optional SDK extras in `pyproject.toml` | Gateway registry, setup, dashboard cards, delivery/reconnect, cron destinations, saved route identities and SQLite history. Removing manifests can change config parsing and UI enumeration. Check adapter discovery, disabled startup, Telegram authorization/reconnect and delivery tests. Keep platform base and registry. |
| Unused provider routes | `providers/__init__.py` imports bundled and installed model modules, reads manifests and entry points. Resolver uses `model`, `providers`, `fallback_providers` and `auxiliary`, credentials and linked SDKs. | Model setup, `hermes model`, dashboard model lists, session overrides, compression/title/vision/cron, cost metadata and cached prompts are consumers. No transcript DB deletion is needed. Removing a route can strand existing pins or trigger fallback billing. Run model discovery, fallback, auxiliary and provider E2E tests before a deletion. |
| Image/video generation, voice output and optional automation | `plugins/image_gen`, `plugins/video_gen`, `agent/image_gen_provider.py`, `agent/video_gen_provider.py`, `speech/`; activation via toolset, provider readiness and extras | Tool registry discovery, schemas and prompt snapshots, setup, slash routing, gateway media attachments and renderers. Vision/image intake and shared Pillow/attachment paths can remain active without generation. Check prompt surface, uploads, Telegram attachments and tool registry. |
| Gateway REST API | Gateway config and API server adapter, configured API key, aiohttp, scoped auth and persistence | OpenAI clients, SSE, durable runs, bot chat/owner helpers, automation and approval endpoints. Some sibling modules are reused by structured clients. Do not equate disabling the listener with eliminating the API package. Validate gateway startup, no API listener, dashboard/TUI/Telegram and scheduled delivery. |
| Electron/TUI/ACP and build targets | Explicit Desktop/ACP launches, Electron/Node/ACP dependencies, workspace and release metadata | Web PTY needs the real TUI. Native RPC contracts and `apps/shared/` may serve reusable clients. Desk/app build disablement differs from package deletion. Keep OS CI and sealed-wheel packaging unless maintaining an intentionally divergent product distribution. |
| Kanban, relay, hosted rooms and remote config | Kind-specific manifests and registration, scoped configuration, DB tables, delivery and room leases | CLI and UI links, dispatch, cron and session ownership, gateway startup and reconcilers. Hide UI through an available preference or a small view change. Preserve existing records while features are idle. Test native session ownership and recovery with optional services inactive. |
| Eval/batch/trajectory packaging | Standalone `evals/`, `batch_runner.py`, `trajectory_compressor.py`; `agent/trajectory.py` has shared AIAgent helpers; setuptools package rules and Docker contexts | Eval tests, dev scripts and build inputs can reference these paths. Check artifact contents, installer updates and imports before omitting any. Keep runtime trajectory hooks and repository fixtures unless an independent product decision justifies changing them. |
| PTY chat presentation | `web/src/pages/ChatPage.tsx` attaches through authenticated dashboard WS to the actual TUI. Uses xterm, terminal sizing, resume/signals, image upload and slash commands. | Use the existing structured Webapp for daily chat, with PTY, TUI and CLI available for recovery. Webapp depends on the Desktop renderer build even without the Electron app. Tests must cover reconnect/resume, stream order, duplicate admission, denial and mobile before changing the default. |
| Optional skills | `skills/`, `optional-skills/`, manifest metadata, skill lookup and install. `tools/skills_tool.py` reads `skills.disabled` and `skills.platform_disabled`; `hermes_cli/skills_config.py` updates them. | PM/package data, dynamic discovery, command completion, skill index and prompt cache. Scope available skills through profile settings. Check aliases, on-demand load and a fresh prompt snapshot. |
| Remote memory, hosted context engines and optional web/automation vendors | Profile-specific providers and kind scanners, optional extras, secrets, `memory.provider`, toolset activation and selected egress endpoints | `agent/agent_init.py`, bootstrap/setup and dashboard memory settings, background sync, contextual prefetch, plugin tools and backups. Stop selecting an unused provider while preserving its records and export path. Removal can alter recall and leave external history behind. Read provider retention policy and run `tests/agent/test_memory_provider_egress.py` and `test_memory_provider_caller_profile.py`. |
| Unused dependencies and redundant options | `pyproject.toml`, `uv.lock`, `pm/`, `pnpm-workspace.yaml`, `hermes_cli/config_defaults.py` and migrations; extras are selected by PM and lazy imports | One import scan misses dynamic discovery, package data, compatibility aliases and updates. Base-library removal affects lock, platform wheels and offline upgrade. Require clean Linux install, dependency delta, CI checks and old-profile boot before touching locks or migrations. |

## Change boundaries

1. Configuration can leave channels, MCP servers, remote memory, API listener, media providers, and unused gateway integrations idle. Verify effective state and service inventory since an existing token or plugin may reactivate a feature.
2. Navigation can hide rarely used administration without changing route availability or authorization. Current `App.tsx` gives a concrete UI integration point, pending an audit of existing preferences.
3. A deploy-artifact exclusion for standalone evals may need a small packaging change after measuring current inclusion and checking update and test flows.
4. Provider-turn ownership, chat presentation migration, multi-surface session writes, and optional-service extraction require explicit contracts and integration verification.
5. Keep persistence, profile identity, authorization, approvals, route admission, prompt cache invariants, dependency management and recovery intact. A single-user deployment still has separate HTTP, Telegram, plugin and subprocess trust paths.

Validate through `scripts/run_tests.sh` and `python scripts/check` in the supported test environment. High-value existing suites include `tests/ci/test_prompt_surface.py`, `tests/tools/test_session_search_profile_scope.py`, `tests/e2e/core/dashboard/test_dashboard_auth.py`, and `tests/gateway/test_api_server_bind_guard.py`.
