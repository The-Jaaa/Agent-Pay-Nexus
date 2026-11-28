> **Shared chronological log:** Read [AGENTS.md](AGENTS.md) for the current coordination protocol before substantial work or adding entries. The original protocol and example below are preserved as historical material; append new dated entries at the end.

# Shared Knowledge & Agent Coordination Protocol

This file is the shared coordination log for all humans and AI agents working on this project.

It may be read and updated by multiple ChatGPT accounts, Gemini agents, coding agents, and other AI systems. The purpose is to preserve important context, decisions, discoveries, changes, and handoffs so that every agent can understand what has already happened without relying on private chat history.

---

## General Rules

1. **Do not delete previous entries** unless they are clearly marked as incorrect, duplicated, or obsolete.
2. Add new information as a **new dated entry**.
3. Use timestamps in **Sri Lanka Time — Asia/Colombo (UTC+05:30)** unless another timezone is explicitly stated.
4. Use the ISO-style timestamp:

   `YYYY-MM-DD HH:MM UTC+05:30`

5. Clearly identify:
   - the human/user making the request;
   - the AI platform or agent;
   - the model, when known;
   - what was done;
   - important decisions;
   - unresolved work;
   - files or components affected.

6. Do not assume another agent has access to the original conversation. Include enough context for the entry to make sense independently.
7. Do not store passwords, API keys, access tokens, private credentials, or other secrets in this file.
8. When correcting an earlier entry, **reference the old entry and explain the correction** rather than silently rewriting project history.
9. Keep routine conversation out of this file. Record information that will help future humans or agents continue the project.

---

## Standard Entry Format

Use the following structure for new entries:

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

---

## Example

### [2026-09-21 22:15 UTC+05:30] — Shared Knowledge Protocol Added

**User:** The-Jaaa  
**Agent:** ChatGPT  
**Model:** GPT-5.6 Sol  
**Type:** Decision / Documentation  
**Status:** Completed

**Context:**  
This repository is being used by multiple human accounts and AI agents. A common format was required so agents can coordinate through `Knowledge.md`.

**Entry:**  
Established a standard format for all future shared-knowledge entries, including timestamps, user identity, AI platform, model, status, decisions, affected files, and next actions.

**Files / Components Affected:**  
- `Knowledge.md`

**Decisions:**  
- Use Asia/Colombo time by default.
- Preserve historical entries.
- Every significant update should identify the user, agent, and model when known.
- Secrets and credentials must never be recorded here.

**Action Items / Next Steps:**  
- [x] Define shared entry format.
- [ ] All future agents should follow this format.

**Notes for Other Agents:**  
Read this protocol before adding or modifying entries in `Knowledge.md`.

---

## Short-Form Entries

For minor but still useful updates, this shortened format is acceptable:

### [YYYY-MM-DD HH:MM UTC+05:30] — Title
**User:** Name | **Agent:** Platform | **Model:** Model | **Type:** Type | **Status:** Status

**Update:**  
Concise description.

**Next:**  
Concise next action, or `None`.

---

## Agent Handoff Convention

When one agent is explicitly leaving work for another agent, use:

**HANDOFF TO:** `<agent/person or "next available agent">`

**Current State:**  
What has already been completed.

**Continue From:**  
Exact point where the next agent should begin.

**Do Not Change:**  
Important constraints, architecture decisions, approved requirements, or behavior that must be preserved.

**Outstanding Questions:**  
- Question 1
- Question 2

---

## Conflict Resolution

If two agents provide conflicting information:

1. Do not silently choose one version.
2. Add a new entry describing the conflict.
3. Reference the relevant earlier entries.
4. Verify against the repository, source documents, tests, or the human project owner where possible.
5. Record the final resolution as a new **Decision** entry.

---

## Source of Truth

The repository contents represent the current implementation.

`Knowledge.md` represents the shared history, context, decisions, and coordination information surrounding that implementation.

When they disagree, investigate the discrepancy rather than automatically assuming either source is correct.

---

### [2026-09-21 22:28 UTC+05:30] — Establish dedicated agent coordination instructions

**User:** The-Jaaa  
**Agent:** Codex  
**Model:** GPT-6  
**Type:** Decision  
**Status:** Completed

**Context:**  
Separate the current coordination instructions from the shared log while preserving all existing repository documentation.

**Entry:**  
Created `AGENTS.md` with the shared protocol, full and short entry formats, handoff conventions, conflict resolution, secret handling, and the read-before/append-after workflow. Added a minimal AI Agent Coordination section to `README.md` and a brief pointer at the top of this log. Preserved the previous contents of both files unchanged. Checked the proposed content for preservation and required protocol sections; no application code changed.

**Files / Components Affected:**  
- `AGENTS.md`
- `README.md`
- `Knowledge.md`

**Decisions:**  
- Keep current coordination rules in `AGENTS.md`, project documentation in `README.md`, and future chronological entries in `Knowledge.md`.
- Retain this log's earlier protocol and example as historical material; use `AGENTS.md` for current rules.

**Action Items / Next Steps:**  
- [x] Define the dedicated protocol and link the three documents.
- No outstanding implementation tasks for this documentation update.

**Notes for Other Agents:**  
Read `AGENTS.md` and this log before substantial work, and append a new entry afterward. Do not rewrite the preserved material above.

