# Product vision

Hermes will be a single-user, self-hosted environment for everyday conversation, research, learning, collaborative thinking, and engineering. Conversation should remain natural even when background jobs discover useful ideas.

## Confirmed requirements

| Area | Requirement |
| --- | --- |
| Conversation | Start, resume, search, and manage durable conversations in a responsive browser interface on desktop and mobile. Retrieve relevant context across conversations. |
| Models | Use the existing Codex connector or actual Codex CLI with appropriate enrollment. Evaluate supported Antigravity or Google OAuth access. Keep transcripts and memory portable across model switches. Prefer subscription or local execution where practical and keep paid usage explicit. |
| Engineering | Work with repositories, project files, terminals, MCP servers, research, documentation, and homelab systems through scoped access. |
| Knowledge | Preserve source conversations and links to original messages. Use local Ollama embeddings. Evaluate the official Memory Wiki. Run extraction and synthesis primarily in the background. |
| Operations | Linux on personal infrastructure with Telegram, local-first state where practical, and a single trusted operator. Select Proxmox VM, LXC, and Docker based on actual isolation and maintenance needs. |
| Constraints | Preserve data integrity, auth, approvals, and recovery. Keep provider policy and account permissions explicit. Keep `main` upstream-aligned and product changes on `personal`. |

## Proposed capabilities and boundaries

- Extract atomic claims with types such as fact, opinion, hypothesis, observation, decision, and open question. Retain attribution, timestamps, uncertainty, revisions, and source links.
- Add automatic summaries, semantic recall, relationship discovery, contradiction review, and views of changing opinions. Surface emerging ideas and possible articles periodically in a dedicated view with review controls.
- Add browser projects with bounded workspaces, file attachments, model selection, tool visibility, and cited memory. Start with projects as metadata over existing sessions.
- Treat simultaneous continuation of one thread from Telegram, CLI, and browser as a product decision. Shared search and read access have a smaller authorization and concurrency surface.
- Single-user scope excludes a commercial SaaS feature mandate. Preserve profile isolation, ownership, and safe defaults for the one operator and any automation principals.

A useful initial release demonstrates durable resume and search, a supported primary model route, Telegram, restore from backup, and the Wiki with no automatic foreground knowledge prompts. Later capabilities depend on those contracts.
