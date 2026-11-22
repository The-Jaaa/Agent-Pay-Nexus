# GitHub Backup Prompt

ID: `6ae25d71-c8a8-83e8-a44d-a35cdf8458ff`

Messages returned by the ChatGPT read surface, ordered from oldest to newest. Tool traces and attachment contents are not exposed by this surface.

## user · 1793220088.064 · 0a3e314a-8287-4ef7-9237-efc1460615b0

I have created a project in Codex to my Software project
there are lot of chats in the project
I want all of them .
NOW I WANT TO SAVE THOSE THINGS TO MY GITHUB.. BCZ WHEN I GET CLUADE OR WHATEVER DIFFERNET AI AGENT.. I CAN USE THAT DATA

prompt

## assistant · 1793220088.064 · 2997b154-7178-4968-8315-f56667c61828

Use this prompt in **Codex**\. It tells Codex to preserve your software project's source code, accessible chat histories, decisions, requirements, and development progress in GitHub, so another AI agent such as Claude, Cursor, or ChatGPT can continue the project.

### Prompt for Codex

:::writing{variant="standard" id="58321"}
# Complete Project Knowledge Backup and AI Agent Handover

I want to preserve **EVERYTHING about this software project** in my GitHub repository so that I can switch between Codex, Claude, Cursor, ChatGPT, or any other AI coding agent without losing project knowledge, decisions, or progress.

**My main goal is ZERO KNOWLEDGE LOSS during AI agent migration.**

## 1. Collect All Available Project Information

Examine the entire current project and all information you can actually access, including:

- All accessible Codex conversations and sessions associated with this project.
- Previous user instructions, requests, and prompts.
- AI responses, explanations, and recommendations.
- Project requirements and specifications.
- Architecture discussions and technical decisions.
- Features requested, implemented, modified, or removed.
- Bugs, error messages, attempted fixes, and successful solutions.
- Database schemas, APIs, frontend and backend implementations.
- Project planning, milestones, and future tasks.
- Existing source code, configuration, and documentation.

**IMPORTANT:** Do not limit your analysis to the current conversation. Investigate whether other project sessions or chat exports are accessible.

If you cannot access certain conversations, explicitly identify that limitation. Never invent missing conversations or claim that you reviewed information you could not access. Explain what I need to export or provide to complete the backup.

## 2. Preserve Original Chat Histories

I want the original conversation records preserved, not just AI-generated summaries.

Create this structure:

```
project-knowledge/
├── README.md
├── chat-history/
│   ├── conversations/
│   ├── conversation-index.md
│   └── missing-conversations.md
├── documentation/
│   ├── PROJECT_OVERVIEW.md
│   ├── REQUIREMENTS.md
│   ├── ARCHITECTURE.md
│   ├── FRONTEND.md
│   ├── BACKEND.md
│   ├── DATABASE.md
│   ├── API_DOCUMENTATION.md
│   ├── FEATURES.md
│   └── SETUP_GUIDE.md
├── development/
│   ├── DEVELOPMENT_HISTORY.md
│   ├── DECISION_LOG.md
│   ├── COMPLETED_TASKS.md
│   ├── CURRENT_PROGRESS.md
│   ├── KNOWN_ISSUES.md
│   ├── FAILED_APPROACHES.md
│   └── FUTURE_TASKS.md
└── ai-handover/
    ├── MASTER_CONTEXT.md
    ├── AGENT_INSTRUCTIONS.md
    ├── CONTINUE_DEVELOPMENT.md
    └── SESSION_HANDOVER.md
```

For every accessible conversation:

- Preserve its complete original content wherever technically possible.
- Preserve chronological order.
- Record conversation titles, timestamps, and identifiers when available.
- Include important code snippets, implementation discussions, and decisions.
- Maintain an index linking each conversation to its corresponding file.
- Do not silently omit conversations because they are long.
- Clearly document missing or inaccessible sessions.

## 3. Generate Comprehensive Project Documentation

Analyze the actual codebase and available conversations to reconstruct the project's full development history.

Document:

1. What the software does and why it is being developed.
2. The complete functional and non-functional requirements.
3. All implemented features and their current behavior.
4. The overall system architecture.
5. Frontend components, pages, navigation, and state management.
6. Backend services, APIs, and business logic.
7. Database structure, relationships, and migrations.
8. Technologies, libraries, dependencies, and versions.
9. Development decisions and the reasons behind them.
10. Current bugs, limitations, technical debt, and unfinished features.
11. Planned features and future development priorities.
12. Installation, configuration, testing, and deployment instructions.

Distinguish between verified codebase behavior, documented intentions, and uncertain historical information.

## 4. Create a Complete AI Handover System

The most important file is:

`project-knowledge/ai-handover/MASTER_CONTEXT.md`

It must contain enough information for a completely new AI agent to understand the project without requiring me to explain everything again.

Include the project's purpose, requirements, architecture, current progress, coding conventions, technical constraints, important decisions, known problems, and immediate next steps.

Create `AGENT_INSTRUCTIONS.md` explaining how future AI agents should work on this project, what conventions to follow, what must not be changed without approval, and how to maintain the documentation.

Create `CONTINUE_DEVELOPMENT.md` with a clear, actionable guide for the next AI agent.

Also create or update root-level `AGENTS.md` and `CLAUDE.md` as appropriate, pointing future agents to the shared knowledge base. Keep the core knowledge agent-independent.

## 5. Preserve Development History

I do not want only the current software state.

Preserve the evolution of the project, including:

- Original requirements and changes over time.
- Why particular implementations were selected.
- Previously rejected solutions and why they failed.
- Important debugging experiences.
- Changes in architecture or design.
- Pending improvements suggested in earlier conversations.

Do not overwrite historical decisions when documenting newer decisions. Record when and why they changed.

## 6. GitHub Backup

After generating the documentation:

1. Check the current Git repository and remote configuration.
2. Keep the complete existing source code intact.
3. Add the knowledge base to the same repository.
4. Check all files for passwords, API keys, tokens, personal information, and other secrets.
5. Exclude sensitive information and explain any necessary redactions.
6. Do not upload private chat histories to a public repository.
7. If the repository is private and safe to use, commit and push the backup to GitHub if access is available.
8. Do not overwrite existing work, rewrite history, or force-push.

Use a descriptive commit message such as:

`docs: preserve project knowledge, conversation history, and AI handover context`

## 7. Verify Backup Completeness

Before finishing, verify:

- All accessible project conversations are accounted for.
- Original conversations are preserved wherever possible.
- All important project decisions are documented.
- The knowledge base matches the actual codebase.
- No fabricated or unsupported information is included.
- The new AI agent has clear instructions for continuing development.
- The GitHub backup includes all intended files.
- No secrets or unintended private data have been committed.

Finally, provide a detailed completion report identifying:

- Number of conversations discovered and backed up.
- Which conversations could not be accessed.
- All documentation files created.
- GitHub commit and push status.
- Any missing information I must manually export.
- Exact instructions for starting work with Claude or another AI agent using this repository.

**Critical instruction:** Do not simply create a generic project summary. I need both the fullest possible historical archive AND a structured, maintainable knowledge base that allows seamless migration between AI coding agents.

Proceed using all information genuinely available to you. Do not delete or modify existing project functionality.
:::

### Important things to know

**Codex may not automatically have access to every separate chat in your project.** This prompt instructs it to check, but it cannot recover conversations that its tools cannot access. Those may need to be exported separately.

I recommend using a **private GitHub repository**, particularly when saving raw AI conversations.

After the backup, you can give Claude this simple instruction\:

> Read `AGENTS.md`, `CLAUDE.md`, and all documents under `project-knowledge/ai-handover/`\. Examine the source code and project documentation, understand the existing implementation and development history, and continue development from the latest recorded state. Do not restart the project or replace existing decisions without understanding them.

One useful practice going forward: ask every AI agent to **update `SESSION_HANDOVER.md`, `CURRENT_PROGRESS.md`, and `DECISION_LOG.md` after each major development session**\. That way, switching between Codex and Claude becomes much easier.

## user · 1793220206.524 · 5214784d-97a6-4da5-bc2e-530f99a00a6f

shall I put in a new chat in the project how>

## assistant · 1793220206.524 · a1e9259a-deb2-4303-ac46-7c2b0fbe3f10

**Yes\! ✅ Create a new chat inside your existing Codex project.** Don't create a new project.

### Follow these steps\:

1. Open **Codex**\.
2. Select your **existing software project**\.
3. Click **New Thread / New Chat (+)**\.
4. Make sure the new chat is using the **same project folder/repository**\.
5. Paste the complete prompt I gave you.
6. Press **Enter** to start.

### One important thing

Even if you create a new chat inside the same project, **Codex may not be able to read all your previous chats automatically**\.

So I recommend adding this instruction at the beginning of the prompt\:

:::writing{variant="standard" id="61942"}
This is a new conversation inside my existing Codex project.

There are many previous conversations associated with this project, containing important requirements, decisions, technical discussions, and development history.

Before starting the backup, investigate which previous conversations and sessions you can actually access.

My objective is to preserve the maximum available project knowledge, including original chat histories, in my existing GitHub repository so I can continue development with Claude or other AI agents.

Do not assume you can access every conversation. Identify any inaccessible sessions and explain how I can provide them.

Now follow the complete backup and AI handover instructions below.
:::

**My recommendation\:** Use a new thread in the same Codex project, paste this introduction followed by the full previous prompt, and make sure the GitHub repository is **private** before uploading conversations.

This will help you create a reusable knowledge base for switching between Codex, Claude, and other agents.

## user · 1793220258.029 · 97a1271b-d435-457d-947a-8d7bf1658844

model?

## assistant · 1793220258.029 · 268901cb-f42a-4f7a-bc62-bf400ffa7305

For your **Codex project backup and AI handover task**, I recommend\:

**GPT-6 Astra — High reasoning**

- **Best quality\:** GPT-6 Astra — High or Extra High
- **Best balance\:** GPT-6.1 Sol — High
- **Not recommended for this complex task\:** Luna

Astra is especially suitable for analyzing a large codebase, reconstructing project documentation, and preparing the GitHub backup. citeturn980313search0turn980313search1

**My choice: GPT-6 Astra + High reasoning.**

Remember that a stronger model still cannot access previous Codex chats unless those conversations are available to it.
