# Shared AI-Agent Coordination Protocol

> Before starting substantial work, read [Knowledge.md](Knowledge.md). After completing substantial work, append a new dated entry to it. Preserve historical entries; record corrections as new entries that reference the originals.

This repository is shared by humans, multiple ChatGPT accounts, Gemini, Codex, and other AI agents. Record enough context for another contributor to continue without access to private conversations.

## Documentation roles

- [README.md](README.md) is the human-facing project overview and the place for setup, usage, and project documentation.
- [AGENTS.md](AGENTS.md) contains the current shared coordination protocol.
- [Knowledge.md](Knowledge.md) is the chronological shared log of decisions, discoveries, changes, and handoffs. Its pre-existing protocol and example are retained as historical material; use this file for current entry rules.

## Working and logging rules

1. Read this protocol and `Knowledge.md` before substantial work, and inspect the relevant repository files. Substantial work includes implementation, meaningful analysis, decisions, bug investigation, and documentation changes.
2. Check recent entries for ongoing work, constraints, unresolved questions, and handoffs before changing overlapping files.
3. After substantial work, append a self-contained entry at the end of `Knowledge.md`. Also log meaningful partial progress when handing off or stopping with a blocker.
4. Keep the log append-only and chronological, oldest to newest. Do not delete, reorder, or silently rewrite historical entries, including their status or checkboxes. Use a new `Correction` or `Update` entry referencing the earlier timestamp and title.
5. Record useful context, outcomes, affected files, decisions, validation actually performed, limitations, and next actions. Distinguish verified facts from assumptions or proposals; do not claim tests or tasks are complete without evidence.
6. Keep routine conversation and repeated information out of the log. Use the full format for substantial work and the short format for minor but useful updates.
7. Before committing, re-read the latest shared log and incorporate concurrent additions. Preserve other contributors' work and do not force-push to overwrite it.

## Timestamps and required metadata

Use Sri Lanka Time, **Asia/Colombo (UTC+05:30)**, in every new entry heading:

`YYYY-MM-DD HH:MM UTC+05:30`

Use the actual entry time converted to Asia/Colombo, not a copied example timestamp. If an event occurred earlier, mention its event time in the body while appending the entry at the end.

Every entry, including short entries and handoffs, must identify:

- **User:** the requesting human's known account, name, or role. Use a stable identifier to distinguish the participating accounts; write `Unknown` if not supplied.
- **Agent:** the actual platform or agent, such as ChatGPT, Gemini, Claude, or Codex.
- **Model:** the model name when known; otherwise write `Unknown / not exposed`. Do not infer a model from another agent's entry.
- **Type:** `Decision | Update | Discovery | Implementation | Bug | Handoff | Question | Plan | Correction`.
- **Status:** `Completed | In Progress | Blocked | Pending | Informational`, reflecting the actual state.

## Full entry format

Copy and fill in this template. Use `None` or `N/A` where appropriate instead of leaving placeholders.

```markdown
### [YYYY-MM-DD HH:MM UTC+05:30] — Short Entry Title

**User:** `<person/account/role>`  
**Agent:** `<ChatGPT / Gemini / Claude / Codex / other>`  
**Model:** `<model name if known>`  
**Type:** `<Decision | Update | Discovery | Implementation | Bug | Handoff | Question | Plan | Correction>`  
**Status:** `<Completed | In Progress | Blocked | Pending | Informational>`

**Context:**  
Briefly explain why this work was performed and any background another agent needs.

**Entry:**  
Describe what was discovered, decided, changed, discussed, or implemented.

**Files / Components Affected:**  
- `path/to/file`
- `component-name`
- `N/A` if none

**Decisions:**  
- Record any decisions that future agents should follow.
- Write `None` if no decision was made.

**Action Items / Next Steps:**  
- [ ] Pending task
- [ ] Another pending task
- [x] Completed task

**Notes for Other Agents:**  
Anything another AI agent should know before continuing this work.
```

Include validation results and any unverified claims under **Entry** or **Notes for Other Agents**. Use repository-relative file paths and known commit, issue, or pull request references when useful.

## Short-form entry format

Use this for minor updates that do not need the full template. Include affected files and important constraints in the update when relevant.

```markdown
### [YYYY-MM-DD HH:MM UTC+05:30] — Title
**User:** Name | **Agent:** Platform | **Model:** Model | **Type:** Type | **Status:** Status

**Update:**  
Concise description.

**Next:**  
Concise next action, or `None`.
```

## Agent handoff convention

Use the full entry format with **Type: Handoff**, retain all required metadata, and add the following fields. Set the status according to the remaining work; do not mark an unfinished task completed.

```markdown
**HANDOFF TO:** <agent/person or "next available agent">

**Current State:**
What is complete, what remains, and what validation has actually run.

**Continue From:**
The exact next action, with relevant files, branch/commit, commands, or references.

**Do Not Change:**
Approved requirements, architecture decisions, constraints, and behavior to preserve.

**Outstanding Questions:**
- Unresolved question or blocker, with the decision or input needed.
- Write None if there are no outstanding questions.
```

The receiving agent reads the referenced material, verifies the current state, and records subsequent progress in a new entry. Never assume private chat context or another agent's uncommitted changes are available.

## Conflict resolution

1. Do not silently choose between conflicting entries, requirements, or implementations.
2. Add a new entry describing the conflict and reference the earlier entries by timestamp and title, with relevant files or commits.
3. Verify against repository contents, source documents, tests, and explicit human instructions where possible. Investigate discrepancies instead of automatically trusting the code or the log.
4. If evidence does not resolve a consequential ambiguity, ask the project owner for the specific decision needed. Record the uncertainty and continue independent work where possible.
5. Record the final resolution and its rationale in a new **Decision** entry. Use a **Correction** entry to correct a factual error, retaining a reference to the original.
6. For concurrent edit or merge conflicts, preserve every contributor's log entries and meaningful changes. Reapply your additions on the latest version; do not overwrite the shared log or rewrite history to resolve a conflict.

## Secret handling

- Never put passwords, API keys, access tokens, private keys, credentials, or other secrets in `Knowledge.md`, documentation, source code, commits, or handoff text.
- Refer to an environment variable or approved secret-store location without recording its value. Redact secrets from command output, logs, screenshots, and examples before sharing.
- If a secret is discovered, do not copy it into a new entry. Notify the project owner without exposing the value so it can be revoked or rotated, and coordinate authorized cleanup. Deleting visible text alone does not remove a secret from Git history.
- Preserve the coordination history by default; any necessary secret removal must be deliberate and must never repeat the exposed value in its explanation.

## Source of truth

Repository contents show the current implementation. `Knowledge.md` records shared history, context, decisions, and coordination. This file defines the current logging protocol. When these disagree, investigate and record the resolution rather than treating a historical entry or an implementation detail as automatically correct.
