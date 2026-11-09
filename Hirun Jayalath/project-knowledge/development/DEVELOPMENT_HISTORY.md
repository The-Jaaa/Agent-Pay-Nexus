# Development history and provenance

This is a reconstruction from archived original messages, existing artifacts, source and test evidence. It is not an invented Git history. The original local checkout had no commits. Migrated session metadata and visible item timestamps can differ; use the original streams for exact recorded ordering.

## 13 August 2026 — initial proposal and technology alternatives

The recovered [Create technology stack proposal](../chat-history/conversations/019ffc8a-5ad9-7812-b71c-1bbb77eaf7c0/transcript.md) session was stored under the separate `SE` workspace. It explicitly identifies AgentOps Team 30 and the same five members, so it belongs in this archive despite its different directory.

The user's mentor suggested an AP2 end-to-end reference demo with Shopping Agent, Merchant, Wallet and Bank, potentially using WSO2 products. Team suggestions included React/Tailwind/TypeScript versus Flutter, Python/FastAPI, PostgreSQL, WebSockets, LangChain/LlamaIndex, Gemini/Claude, WSO2 Agent Manager/Identity Server/AI Gateway, MCP/A2A and JSON-LD/JSON-RPC. These were alternatives and proposals, not proof of implemented integrations. A three-page proposal was produced. A linked ChatGPT project required login and its contents were unavailable in that historical session.

## August–September 2026 — balanced scope and component ownership

[Plan balanced team workload](../chat-history/conversations/01a025fb-4e78-7102-9884-ffa1070a0873/transcript.md) records repeated refinements over a one-year, five-person plan. Early allocations put Bank with Udeshika and integration/deployment with Kamburawala. The user identified uneven difficulty and required all members to cover frontend, backend and database work. The user explicitly made integration/deployment shared, introduced Audit as a bounded component, and requested Bank/Audit ownership exchange. Current ownership is recorded in PROJECT_OVERVIEW and WORK_DISTRIBUTION.

The same long session continued through proposal-based Activity/UML/state/requirements/EER/use-case work. At an earlier stage the user stated no software had yet been implemented; diagrams were based on the proposal. This matters when interpreting strong historical validation statements.

## September 2026 — proposal, Gantt and deployment target

[Add proposal timeline](../chat-history/conversations/01a0afce-5c81-74f3-a814-9fb59b9da12a/transcript.md) requested guideline-compliant structure, line spacing, a Gantt timeline, development/testing-tool tables, all 17 functional and 13 non-functional requirements, supervisor signature space, and Choreo as a potential WSO2-supported deployment target with Docker fallback. Detailed requirements moved to appendices to preserve the main proposal length.

Its stored record includes later signed-PDF handling: preserve the original signed revision/widget while modifying other content, add similar-project background research, and seek re-signing because changed content is not covered by the old signature. Original rollout is missing; the surviving item projection may not represent every original revision.

The separate team GitHub repository's six commits (21–22 September) created/refined shared coordination documents and renamed Agent-Ops-AP2 to Agent-Pay-Nexus. All accessible document revisions and commit metadata are preserved under [team-repository](../supporting-artifacts/team-repository/README_BACKUP.md). That repository is separate from this new personal backup and was not modified.

## September–October 2026 — UML, state and terminology correction

[Class diagram](../chat-history/conversations/01a0d20d-55c6-7a00-ba85-81a7924d63a4/transcript.md) and [sequence diagram](../chat-history/conversations/01a0d2d5-bda6-73c2-addc-43a4695296d2/transcript.md) histories record editable-diagram requirements, clipping/routing/arrow corrections and identifying final versions among drafts. The user rejected image-only substitutes. A brief [cross-chat continuity exchange](../chat-history/conversations/01a0d42c-aabe-7ed2-b919-51dcc68a64b5/transcript.md) demonstrates that a new chat did not inherently have the other chats' context.

State-model audits corrected pseudostates and guards, kept Pending terminal for the modeled attempt, and avoided unsupported CheckoutMandate lifecycle states. Earlier assistant Cart Mandate interpretations were superseded by the user's explicit Checkout Mandate terminology correction. EER/use-case revisions removed unsupported concepts and moved mandate creation behind explicit approval. These originals and corrected artifacts remain preserved; older assurances are not silently rewritten.

## 19–27 October 2026 — contribution diagrams and report revisions

[Create 25 contribution diagrams](../chat-history/conversations/01a15300-a208-7ff0-895e-a2d1a9973d10/transcript.md) covers five diagrams per member, targeted relationship/approval/audit/idempotency corrections, editable combined draw.io files, validation matrices and preservation manifests. Revisions explicitly distinguished local validation from inaccessible Lucid canvases and conceptual schema assumptions needing team ratification.

The same session contains interim-report formatting, guideline, individual-contribution and UI appendix revisions, AP2 responsibility corrections, descriptions/assumptions, and reminders not to claim completed backend/database work when only team designs existed. [Describe 25 diagrams by contribution](../chat-history/conversations/01a1629b-68c5-79b3-8722-6b3d24b0508b/transcript.md) supplies the related description request/prompt. Multiple 'final' folders are revision-specific; compare manifests rather than assuming every filename is canonical.

## 22 October 2026 — common local implementation baseline

The contribution session later authorized a full-stack plan and records creation of the current `agentpay-nexus/` MVP. Its implementation validation file reports four backend tests, one frontend test, build and browser smoke checks. SQLite was chosen for local execution; PostgreSQL/Compose configuration was included. Five logical component APIs were packaged in one FastAPI process. HMAC credentials and TrustedSurface(UserAuthorized) are demo placeholders. Docker/Choreo were untested. Individual authorship was explicitly left to subsequent real member commits.

Fresh backup checks reproduced the four backend tests, one frontend test and production build. They do not validate every earlier assistant claim or intended requirement.

## 24–27 October 2026 — Figma, 2FA, UI/UX and presentation preparation

[Create 2FA flowchart](../chat-history/conversations/01a16cd8-a8e4-7e60-88db-be03da89c667/transcript.md) expanded into prototype teaching, screen ownership, UI editing, role/workspace explanation, viva questions, presentations and video requests. Historical materials distinguish 15 main/37 active/99 total Figma frames from five implemented workspaces. Login/2FA remain proposed/prototype material, not implemented authentication.

[Project idea explanation](../chat-history/conversations/6adfa765-06d0-83ec-99c4-7045577bbae4/transcript.md) and [Merchant Operations Guide](../chat-history/conversations/6adfadae-dd40-83e8-99c3-696894099b5c/transcript.md) add project and Merchant teaching/presentation history, especially reservation versus deduction, changed-price renewal, expiry release and complete-once behavior. Some of those intended Merchant operations are absent from current code. Attachment placeholders remain because these chat surfaces did not expose their contents.

The newly recovered [Find SRC Page](../chat-history/conversations/6ae06c67-94a8-83e8-88d7-94cfb1175573/transcript.md) chat contains AgentPay presentation guidance and an explicit assistant correction: a generated illustrative Gantt chart ending in August 2026 did not match the uploaded Interim Report's stated October 2026–March 2027 development/testing/reporting schedule. The report itself was not rechecked in this November archive pass; treat the schedule as a historical chat claim until compared with the source report. The same chat explains acceptance criteria for Merchant user story US05 and cautions that UI prototypes alone do not prove implementation.

## 29 October 2026 — archival migration baseline

This task recovered the locally available relevant histories, preserved the surviving original message/tool fields, created structured documentation/handover, inventoried original artifacts and created a new private repository at the user's request. Ten related Codex sessions plus two ChatGPT conversations are archived; three unrelated workspace sessions are separately accounted for. Five older relevant Codex rollout files are absent, with stored items recovered instead. See missing-conversations and BACKUP_VERIFICATION for the exact limits and final Git status.

## 9 November 2026 — append-only archive continuation

The repeated backup request led to a fresh app/project and local-rollout discovery. It added one new project Codex chat and two related ChatGPT conversations (“GitHub Backup Prompt” and “Find SRC Page”), and preserved the October backup chat's post-cutoff visible records in a dated supplement. The relevant archive now contains 15 conversations. No application behavior changed.
