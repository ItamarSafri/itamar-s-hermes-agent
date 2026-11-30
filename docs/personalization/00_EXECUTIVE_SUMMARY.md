# Hermes personalization assessment

**Recommendation.** Keep Hermes as the owner of conversation history, model routing and policy. Establish an isolated Linux baseline with Hermes Webapp, the admin dashboard, CLI, and Telegram. Enable the pinned official Memory Wiki as the initial history browser. Use the existing structured Webapp for everyday chat and keep custom knowledge processing in a separately maintained plugin.

| Reproduction detail | Observed before writing |
| --- | --- |
| Checkout | `personal`, `313f51662ec9c3e8a5c20f65d6aa17e775192145` |
| Working tree | Clean, one commit ahead of the local `origin/personal` tracking ref |
| Local `main` | `3262199066ca1137896b3f09aca5bf8ff919e8d7`, tracking `origin/main`. Diff from merge base contains only the `AGENTS.md` branch note. |
| Version | `pyproject.toml` declares `0.0.0`. No reachable tag was reported by local `git describe --tags --always`. Distribution base version is install-stamp dependent in `hermes_cli/__init__.py`. An installed release version was outside the evidence collected. |
| Method | Static inspection of the tracked checkout and official sources, 30 November 2026, Asia/Jerusalem. Runtime, entitlement, and deployment checks remain implementation gates. |

- Hermes already has two distinct Codex modes. `openai-codex` can make direct Responses calls with Hermes owning the loop. Opt-in `model.openai_runtime: codex_app_server` invokes the actual CLI binary with Codex owning the turn. Use one execution owner per turn.
- Google’s FAQ excludes embedding consumer-plan Antigravity CLI inside third-party apps. Hermes has separate Google AI Studio and hidden Solstice OAuth routes. Treat Google account entitlement and permitted use as pending validation. [Google Antigravity FAQ](https://antigravity.google/docs/faq/)
- The official Wiki presents deterministic subject and daily views plus a read-only persistent-memory audit. Build source-linked insights and Ollama retrieval beside it using the same transcript authority. [Pinned Memory Wiki backend](https://github.com/NousResearch/hermes-official-plugins/blob/f814c83d070944b376f16b20379867d64cef3d4b/memory-wiki/dashboard/plugin_api.py)
- Hermes already ships a structured browser chat through its Webapp, which serves the Desktop renderer over session RPC. The separate admin dashboard embeds the TUI. Verify Webapp usability on mobile and where the pinned Wiki appears before changing the frontend.
- The greatest immediate simplification is operational. Enable Telegram only, select explicit model and auxiliary routes, expose a small technical toolset, and keep optional integrations, media generation, and services inactive. Keep authorization, profile scope, persistence, compression, approvals, and recovery.

The principal risks are cross-surface session ownership, third-party execution policy, transcript divergence, background memory leaking or retaining deleted material, and carrying unnecessary upstream diffs. Outstanding decisions include Linux topology, remote access, authorized provider routes, retention, and whether browser and Telegram should share a writable thread. Start with an isolated Linux baseline and restore drill. See [roadmap](10_ROADMAP.md) and [decision register](11_OPEN_QUESTIONS.md).
