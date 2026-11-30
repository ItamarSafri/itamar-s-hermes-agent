# Open questions and evidence limits

| Priority | Decision or uncertainty | Proposed default and how to resolve |
| --- | --- | --- |
| P0 | Linux execution topology, storage and backup boundary | Start in a dedicated unprivileged service environment. Prefer a VM when strong workload isolation is needed. Compare LXC/Docker sandbox and mount requirements on the actual Proxmox host. Record restore objectives. |
| P0 | Remote browser access and identity | Prefer private network access with authenticated Webapp. Prove proxy/Host/Origin handling, signed-out refusal, scoped uploads and sign-out on actual mobile and desktop. |
| P0 | Intended Codex semantics | Pick Hermes-owned direct Responses for cross-provider/tool consistency if the account route is permitted and works. Evaluate App Server when actual CLI behavior is required, with per-ingress permission and transcript parity. Inspect account billing without recording credentials. |
| P0 | Google entitlement | Google excludes consumer-plan host-app wrapping of AGY. Determine whether Solstice is an available and authorized broker route for this account and deployment, or whether AI Studio/Vertex is acceptable with explicitly bounded API billing. Otherwise defer Google. [Google FAQ](https://antigravity.google/docs/faq/) |
| P0 | Paid usage and outage policy | Define permitted main/auxiliary/fallback routes. Prefer fail-closed billing policy and a visible failure on unapproved fallback. Separate conversational quota from background processing budgets. |
| P0 | History access across surfaces | Start with same-profile read/search. Decide if CLI handoff and Telegram topic ownership meet the need for continuation. Require single admission owner and test simultaneous traffic before enabling shared writes. |
| P1 | Memory capture, deletion and model egress | Decide treatment of hidden, temporary, restricted and historical conversations. Default to selected projects or a synthetic fixture, local embeddings, and strict exclusion from recall on deletion. Define policy for Wiki cache, exports and retained backups. |
| P1 | Source identifiers | Validate message UID and around-message links across compression, export/import, rewinds, backend switch and backup restore. Scope identifiers by profile/store and keep versioned origin metadata. |
| P1 | Native Webapp Wiki and mobile adequacy | Verify exact pinned plugin enablement and compatibility in browser Desktop, including auth and link behavior. Keep the dashboard tab available and fix concrete usability gaps. |
| P1 | Background processing limits | Pick schedule, CPU budget, latency, whether extraction may leave host, and where feedback is reviewed. Isolate from turn workers, use an idempotent queue/cursor, and keep digests out of routine conversations unless requested. |
| P2 | Upstream synchronization cadence and CI scope | Repair or confirm the upstream URL in an approved follow-up. Agree on a promotion cadence, security triage route and artifact policy. Keep contractual OS and package coverage until a supported-target decision. |

## Verification limits

- This is static repository discovery at the recorded checkout. No authenticated provider calls, runtime boot, dependency install, test execution, device UX run or personal-data inspection was performed.
- The pinned Memory Wiki manifest, API, cache, core aggregation, registration, dashboard manifest and Desktop contribution were inspected. Installation, supported focus/navigation behavior, profile isolation and cache deletion still require runtime verification.
- No installed version was inferred from the checkout placeholder. Local remote-tracking refs are a reproducibility detail. Git remotes were not fetched.
- UI compatibility with external frontends and parity across channel/runtime combinations are hypotheses to exercise. Keep acceptance criteria tied to actual transcript, authorization and recovery behavior.
