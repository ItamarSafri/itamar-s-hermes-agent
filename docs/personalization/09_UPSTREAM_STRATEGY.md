# Upstream and fork strategy

Keep `main` aligned to the canonical upstream and develop personalization on `personal`. The local merge-base diff at assessment time contains only the branch note in `AGENTS.md`. The configured `upstream` URL ends in `hermes-agent.gi`, while local `main` tracks `origin/main`. Verify the canonical URL and remote policy before the first approved synchronization. The current assessment used local refs, so their freshness against upstream is unknown. [Canonical Hermes repository](https://github.com/NousResearch/hermes-agent)

## Placement of changes

| Need | Preferred placement | Maintenance implications |
| --- | --- | --- |
| Routing, enabled functions and deployment | Profile config and private deployment overlay, separate from base defaults | Secrets remain outside Git. Explicit configuration survives updates and avoids conflict churn. |
| Knowledge extraction and presentation | External pinned plugin using `PluginContext`, supported dashboard/native contributions, read-only transcript interfaces and idle tasks | Keep integration tests against upstream pins. Version plugin schema independently and make the index rebuildable. |
| Model endpoint integration | Published provider profile/plugin using existing transport contracts, or existing supported routes | Provider API modes, auth and response handling are separate. Avoid direct imports of specific core internals from the plugin. |
| Browser adaptation | Shared Desktop renderer contributions and narrow overrides documented by Webapp parity tests | Use stock Webapp first. Reuse existing project and session contracts. |
| Owner, event or permission gap | Small upstreamable change to its existing seam with behavioral tests | Changing `conversation_loop.py`, persistence DDL, `runtime_provider.py`, session authority or auth gates carries a high merge and integrity cost. |

Review `hermes_cli/data/plugin_api.json` and conformance tests for supported Python interfaces. Validate dashboard/desktop contribution compatibility and the read-only `SessionDB` facade against each promoted upstream release. Preserve open-source notices from the root MIT license, including the copyright and permission notice when copying substantial portions. Preserve third-party and plugin attribution and applicable terms separately. MIT distribution rights cover source code, with vendor inference access governed by provider terms.

## Synchronization runbook for future approval

1. Verify remotes and inspect upstream release, security, lock and migration changes. Record candidate SHA, supported SDKs and plugin pins. Keep a protected reference to the last deployed SHA.
2. Update the upstream baseline through the configured canonical remote and integrate on a disposable branch or worktree. Prefer promoting a tested coherent upstream release or commit range. Cherry-pick an isolated urgent fix with provenance when waiting for a full update would expose a relevant issue.
3. Apply a short, reviewable personal patch stack. Rebase unpublished work where practical. Coordinate published-history changes explicitly and follow the repository's rebase-before-merge rule for PRs. Track upstreamable fixes apart from personal deployment choices.
4. Run `python scripts/check` and targeted suites via `scripts/run_tests.sh` in isolated homes. Smoke install/update, restore a sanitized backup, and exercise Telegram auth, Webapp, provider routing and switch, search and Wiki. Prompt or tool surface changes require the repository's snapshot workflow. PM/manifest changes require lock validation.
5. Promote after verification and approval. Restore from the tested pre-upgrade backup if a migration makes the old image incompatible. Keep rollout, rollback and secrets outside the patch stack. Follow `SECURITY.md` for private reporting and patch handling.
