# Repository architecture

## Runtime layout

`pyproject.toml` maps `hermes` to `hermes_cli.main:main` and `hermes-acp` to `acp_adapter.entry:main`. The checkout launcher and `hermes_bootstrap.py` select the PM runtime. `cli.py:HermesCLI` composes the legacy CLI. `tui_gateway/entry.py:main` provides the Python backend for `ui-tui/` and native desktop RPC clients. `gateway/run.py:GatewayRunner` owns messaging adapter lifecycles. `hermes_cli/web_server.py:start_server` assembles FastAPI and the admin dashboard from `web/`. `gateway/run_api.py:start_gateway_api` serves structured Webapp from the shared Desktop renderer when configured. The optional gateway OpenAI-compatible server is a separate ingress. `website/` is documentation, `pm/` manages installed runtimes, and `tests/`, `tests-js/`, `evals/` cover different verification workflows.

```mermaid
flowchart LR
  CLI[CLI] --> Agent[AIAgent]
  Web[Admin dashboard and embedded terminal] --> TUI[TUI and structured session RPC]
  Webapp[Browser Webapp with Desktop renderer] --> TUI
  Desktop[Desktop] --> TUI
  ACP[ACP entry] --> Agent
  TUI --> Agent
  Telegram[Telegram] --> Gateway[GatewayRunner]
  HTTP[Optional gateway API] --> Gateway
  Gateway --> Agent
  Agent --> Store[Profile persistence]
  Agent --> Provider[Model transports]
  Agent --> Registry[Tool registry]
  Plugins[Plugins and skills] --> Registry
  Web --> Store
```

## Conversation lifecycle

The gateway derives a routing identity from source and configuration, opens or recovers a session through `gateway/session.py:SessionStore`, and runs the turn via `gateway/run_turn_runner.py:TurnRunner`. CLI session handling lives in `hermes_cli/cli_session_mixin.py`. Structured clients use `tui_gateway/methods_session.py` and `methods_prompt.py` with profile-bound authority and admission. A route key, canonical session ID, continuation lineage, provider thread ID, and client-visible title serve different purposes. `hermes_scope.py` and `hermes_constants.py:get_hermes_home` resolve profile state. A session resume can read history before a new turn acquires write authority.

```mermaid
flowchart LR
  Incoming[Authenticated input] --> Scope[Resolve profile and source]
  Scope --> Find[Create or resolve session]
  Find --> Admit[Admit turn and load current history]
  Admit --> Run[Execute and stream]
  Run --> Save[Persist messages and turn state]
  Save --> Idle[Search or resume]
  Idle --> Admit
  Save --> Reset[Reset or continue in descendant]
  Reset --> Find
```

## Execution and context

`run_agent.py:AIAgent` delegates through `agent/turn_facade.py:TurnFacadeMixin.run_conversation` to `agent/conversation_loop.py:run_conversation` and `_run_conversation_turn`. `build_turn_context` stages the user input, resolves history and per-turn context, collects pre-model hooks and memory, and persists the input. `agent/system_prompt.py:build_system_prompt_parts` builds stable instructions from configured identity, context and skill surfaces. `build_api_messages` assembles provider input. `run_preflight_compression`, the active context engine, and post-tool compaction budget the working context. `agent/context_compressor.py` and `agent/conversation_compression_store.py` govern summaries and persisted continuity. Compression folds the model context while history and lineage remain retrievable on supported paths.

```mermaid
flowchart TD
  A[Turn facade and lease] --> B[Build context and persist input]
  B --> C[Preflight and compression]
  C --> D{Turn owner}
  D -->|Hermes| E[Assemble request and invoke model]
  E --> F[Normalize response]
  F --> G{Tool calls}
  G -->|Yes| H[Persist intent and execute tools]
  H --> E
  G -->|No| I[Finalize response and persist]
  D -->|Codex App Server| J[Run Codex turn and project events]
  J --> I
  E --> K[Retry or recover within policy]
  K --> E
```

## Provider interactions

```mermaid
sequenceDiagram
  participant R as Runtime resolver
  participant A as AIAgent
  participant N as Native transport
  participant X as Codex App Server
  A->>R: Resolve model, credentials and API mode
  alt Hermes-owned
    A->>N: Project history and tool schemas
    N-->>A: Stream and normalized model response
    A->>A: Execute Hermes tool calls if requested
  else Codex-owned
    A->>X: Start or resume thread and send prompt
    X-->>A: Stream items, approvals and completion
    A->>A: Project transcript and store thread link
  end
```

`providers/__init__.py`, `providers/base.py:ProviderProfile`, `hermes_cli/runtime_provider.py:resolve_runtime_provider`, credential pools, and `agent/transports/` are separate layers. Provider discovery selects metadata and request behavior. Session switching and runtime handoff additionally depend on history projection and ownership. See [provider assessment](06_PROVIDER_ARCHITECTURE.md).

## Tool execution

```mermaid
flowchart LR
  Builtins[Built-in registration] --> Reg[Scoped ToolRegistry]
  MCP[MCP discovery] --> Reg
  Plug[Plugin registrations] --> Reg
  Reg --> Surface[Resolved tool surface]
  Model[Model tool call] --> Round[Validate and persist call]
  Surface --> Round
  Round --> Dispatch[handle_function_call]
  Dispatch --> Policy[Tool-specific guards and approvals]
  Policy --> Handler[Local handler or MCP adapter]
  Handler --> Result[Persist and project correlated result]
  Result --> Model
```

`tools/registry.py:discover_builtin_tools` scans registration-bearing modules, and `toolsets.py` plus `model_tools.py` choose the schemas to send. Dynamic capability checks and scope overlays do not give permission to mutate an in-flight turn's surface. `turn_tool_round.py:run_tool_round` gates execution on a successful canonical append. `model_tools.py:handle_function_call` dispatches to handlers. Terminal, files, browser and MCP add distinct enforcement. `tools/mcp/discovery.py` registers live server tools and `tools/mcp/handlers.py` maps call results and failures. MCP tools can start child processes or cross network and credential boundaries.

## Memory lifecycle

```mermaid
flowchart LR
  Turns[Turns] --> DB[Profile state.db]
  DB --> FTS[Session search]
  DB --> Wiki[Official Wiki views]
  Turns -->|Curated memory tool| Files[MEMORY.md and USER.md]
  Files --> Prompt[Stable prompt snapshot]
  Turns -->|Optional sync| Provider[MemoryProvider]
  Provider -->|Prefetch at turn start| TurnContext[Turn context]
  Files --> Wiki
  DB -.-> Worker[Proposed background derivation]
  Worker -.-> TurnContext
```

`hermes_state.SessionDB` is the profile-scoped compatibility facade over repositories assembled by `persistence_assembly.py`. Runtime, authority, workers and gateway repositories share profile scope and SQLite infrastructure. `agent/memory_manager.py:MemoryManager` mediates optional provider prefetch, sync, checkpoints, and teardown. Context compression, built-in curated notes, transcript search, and derived knowledge have different retention and correctness contracts.

## Plugin and skill lifecycle

```mermaid
flowchart LR
  Bundled[Bundled manifests] --> Discovery[Scoped discovery and enable policy]
  Catalog[Pinned installed packages] --> Discovery
  Local[Local plugins] --> Discovery
  Discovery --> Loader[Plugin loader]
  Loader --> Ctx[PluginContext]
  Ctx --> Tools[Tools and providers]
  Ctx --> Hooks[Hooks and idle tasks]
  Ctx --> Gateway[Platform and UI contributions]
  Skills[Skill roots and SKILL.md] --> Index[Skill index and on-demand body]
  Index --> Agent[Turn context and skills tool]
```

`hermes_cli/plugins.py:PluginManager`, `plugins_loader.py`, `plugins_context.py`, `plugins_dispatch.py` and the published `hermes_cli/data/plugin_api.json` define the supported extension path. Provider discovery additionally runs through `providers/__init__.py`. `tools/skills_tool.py` resolves skill content and visibility. Tool hooks, `pre_llm_call`, `post_llm_call`, session and compaction events have different timing. A hook that needs a committed transcript should reconcile through the store. `hermes_cli/plugins_idle_tasks.py` and `cron/scheduler_tick.py:tick` provide separate background facilities. `cron/jobs.py` persists jobs and output per profile.

## Configuration and trust

`hermes_cli/config.py:load_config` and `config_defaults.py` resolve defaults and local YAML, with profile-bound secrets and plugin contributions. `gateway/config_loader.py` merges platform configuration. Security relies on OS isolation, gateway authorization, per-surface auth, approval flow, credential scoping and redaction, and profile-specific persistence. Plugin enablement grants code trust. See `SECURITY.md` sections 2 and 4. Usernames, titles and session IDs serve routing and display, so transport access and session authorization must be checked separately.

The Telegram manifest and `plugins/platforms/telegram/adapter.py` supply the adapter and setup hooks. The token is `TELEGRAM_BOT_TOKEN`, and the adapter consults `TELEGRAM_ALLOWED_USERS` and chat/group-specific gates through the runner authorization chain. `platform_toolsets` and `agent.disabled_toolsets` restrict model-facing capabilities. `skills.project_discovery` and `skills.trusted_project_dirs` gate project skill roots. Profile-local `mcp_servers` describes configured servers while the `mcp` block controls runtime behavior. Keep OS isolation for process and filesystem boundaries because approvals and guard heuristics operate at other levels.
