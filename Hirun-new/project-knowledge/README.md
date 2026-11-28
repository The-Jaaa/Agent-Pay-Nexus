# Project knowledge archive and AI handover

**9 November 2026 update:** The original October backup has an append-only conversation supplement. The [conversation index](chat-history/conversation-index.md) now tracks 15 relevant conversations, and [missing records](chat-history/missing-conversations.md) identifies what still requires manual export. The application implementation and test baseline were unchanged in this archival pass.

Prepared on **29 October 2026, Asia/Colombo**. Source event timestamps remain in their recorded UTC form. The execution host's clock differed from the client date; chronology is not silently rewritten.

Start with [MASTER_CONTEXT](ai-handover/MASTER_CONTEXT.md), [current progress](development/CURRENT_PROGRESS.md), and [continuation guide](ai-handover/CONTINUE_DEVELOPMENT.md).

## Evidence and confidence

- **Verified code:** directly inspected source definitions and current test/build results. Tests establish only the scenarios they exercise.
- **Documented intention:** requirements, proposals, conceptual UML and historical requests. These may exceed the MVP.
- **Historical report:** a prior user or assistant statement, preserved with its source. Prior validation claims were not all rerun.
- **Uncertain/missing:** explicitly listed information that cannot be independently recovered or verified.

Original user/assistant text and available tool records are in [chat-history](chat-history/conversation-index.md), subject to documented privacy redactions. This is not a byte-identical export of internal engine logs. Model reasoning, engine prompts, repeated telemetry and inline binary media are excluded. No long conversation was excluded because of length. Five historical Codex sessions have only their stored item projection because their original rollout file is absent. The ongoing backup chat is a cutoff snapshot.

## Contents

- [Conversation index](chat-history/conversation-index.md) and [missing records](chat-history/missing-conversations.md).
- [Project overview](documentation/PROJECT_OVERVIEW.md), [requirements](documentation/REQUIREMENTS.md), [architecture](documentation/ARCHITECTURE.md), [frontend](documentation/FRONTEND.md), [backend](documentation/BACKEND.md), [database](documentation/DATABASE.md), [API](documentation/API_DOCUMENTATION.md), [features](documentation/FEATURES.md), [setup](documentation/SETUP_GUIDE.md).
- [Development history](development/DEVELOPMENT_HISTORY.md), [decisions](development/DECISION_LOG.md), [completed work](development/COMPLETED_TASKS.md), [progress](development/CURRENT_PROGRESS.md), [issues](development/KNOWN_ISSUES.md), [failed/superseded approaches](development/FAILED_APPROACHES.md), [future work](development/FUTURE_TASKS.md).
- [Agent instructions](ai-handover/AGENT_INSTRUCTIONS.md), [continuation guide](ai-handover/CONTINUE_DEVELOPMENT.md), [session handover](ai-handover/SESSION_HANDOVER.md).
- `evidence/`: inventories, hashes, test results, API/schema snapshots, privacy and verification records.
- `supporting-artifacts/`: redacted searchable document text and historical editable diagrams/plain-text artifacts.
- `tools/`: reproducible archival and catalogue scripts. Read them before running; the initial conversation snapshot refuses to overwrite itself.

## Limits

Zero knowledge loss cannot be certified. Unknown/deleted/other-device sessions, hidden conversation branches, missing original rollouts, unavailable attached media and live design histories may contain additional knowledge. See the [specific recovery instructions](chat-history/missing-conversations.md). PDF/DOCX text extraction preserves searchable content but not images, layout, cryptographic signatures or all document metadata. Original binaries remain local and are catalogued by hash; do not mistake text extraction for a full binary archive.

Do not load the entire archive into an agent at once. Use the master context first, then follow specific citations and search `transcript.md`, requirements and artifact text as needed.
