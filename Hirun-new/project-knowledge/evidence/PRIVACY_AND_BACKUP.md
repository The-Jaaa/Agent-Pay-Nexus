# Privacy, redactions and backup scope

## November 2026 supplement

The 9 November update preserved two newly discovered related ChatGPT conversations and a fixed snapshot of the new Codex backup chat, plus the old backup chat's continuation. Three current-chat tool outputs that exposed unrelated conversation discovery/read content were replaced by omission markers and hashes; they are not part of the project archive. The October snapshots remain untouched. The November scan reported zero recognized secret/contact patterns and zero new binary-review findings. The source and matching count checks passed. The private destination was still reachable through authenticated Git and returned 404 to an unauthenticated repository API request. This is evidence of access control, while the October authenticated metadata check remains the definitive recorded privacy verification.

## Destination and authorization

The user requested preservation in GitHub, supplied username `hirunjayalath`, then clarified that no personal repository existed and explicitly authorized creation. Created `https://github.com/hirunjayalath/agentpay-nexus` as **private** and verified that setting through GitHub's repository metadata. This private repository is the destination. A separate team repository was investigated read-only and was not changed.

The existing standard Git credential helper authenticated the requested account. Credentials were passed only to GitHub authentication in memory; no token value was printed, written into the repository or copied from an authentication store. GitHub connector access was enabled during the task. Normal Git/GitHub API supplied repository creation/push capabilities absent from the connector's creation tools.

## Redacted or excluded material

- Provider/API tokens, bearer values, JWTs, private-key blocks, credential-bearing database URLs and opaque credential assignments in evidence copies where recognized.
- Email addresses, phone numbers and student identifiers in copied chats/report text, and access-grant query values such as Lucid invitation IDs, signed URL signatures and Canva edit-link token paths.
- Unrelated sidebar thread/project metadata encountered during discovery. Three unrelated workspace session bodies were never exported.
- Internal engine prompts, reasoning records, duplicated telemetry and inline binary media. The archive preserves original outward user/assistant and tool fields, not engine-internal logs.
- Runtime databases, `.env` overrides, authentication stores, private key/container files, dependency installations, caches and temporary executables are ignored/excluded from Git.
- Original binary reports, signatures, document images, screenshots, audio, videos and ZIPs remain local. Redacted text and editable text-based diagram history are in Git. The local-only original-artifact ZIP is ignored and must be reviewed before sharing.

Original application source and historical generation scripts remain unchanged. **Known demo/test secrets** are intentionally retained (HMAC demo defaults, demo admin header and Compose PostgreSQL credentials) because they are part of the runnable reference source, not discovered production credentials. They must be replaced and the configuration design hardened for non-demo use. Original source ownership tables/scripts retain team names/student attribution already embedded in those source files; conversational/report copies redact student IDs. This is deliberate private project authorship material, not an accidental public disclosure. No unrelated personal chat bodies are included.

The scanner records match kinds/locations/hashes, not matched secret values. Source-level redaction false positives for escaped FastAPI decorators were corrected by re-reading the same original records; JSON validity and per-stream counts were rechecked. The validation re-export retains the same item IDs/source lines and rollout byte cutoff. Some live stored tool results can be more complete when reread; that limitation is recorded rather than claiming an immutable engine snapshot.

## Fidelity and inventories

- `chat-history/archive-manifest.json`: conversation identities, original source hashes/bytes where available, stream counts, coverage, redactions and validation notes.
- `privacy-scan.json`: all intended Git files, pattern findings, count checks, unchanged-source checks and scan limits.
- `workspace-inventory.json`: original relevant workspace artifact paths, sizes and hashes, excluding installed dependencies/caches/tooling.
- `external-file-inventory.json` and `attachment-reference-inventory.json`: identifiable input/attachment paths and availability. These inventories include machine-specific paths to support recovery; paths alone do not include private file contents.
- `document-inventory.json`: document paths, duplicate hashes, extraction destinations, signature-field/media counts and extraction errors.
- `artifact-copy-manifest.json`: original versus exported editable/text artifact hashes; redactions can make copies intentionally different.
- `local-originals-manifest.json`: local-only original ZIP contents/hash and exclusion limits. It is not uploaded.

There were initially 324 candidate document paths and 176 distinct successful PDF/DOCX text extractions. Recovery of the earlier SE proposal added one original proposal, bringing these to 325 paths and 177 distinct text extractions. The one extraction failure was a Word `~$` lock/owner file that is not a DOCX package, not a failed full report. Text extraction does not preserve images/layout, signatures or all metadata. A filename saying Final is not a guarantee that it is the approved canonical version; history/change manifests remain available.

Pattern scans and manual source review cannot mathematically prove the absence of every unknown secret or private detail. No verified live credentials are intended for this backup, and all detected findings must be resolved before push. Keep the repository private; review any future export before staging it. Never publish this archive as a public repository without a separate content/privacy review.
