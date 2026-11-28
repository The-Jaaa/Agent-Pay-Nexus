# Separate team repository reference snapshot

Source: `https://github.com/The-Jaaa/Agent-Pay-Nexus`, verified private; default branch main; observed head `265dd93554b5938ec14b9c48b796d2210672a6af`.

Read-only GitHub connector retrieval exposed six commits and only AGENTS.md, Knowledge.md and README.md at the current head. `commits.json` preserves returned commit metadata with email/access-data redactions. `history/<commit>/` preserves every available root document at each of those six commits (14 file versions). Current coordination protocol and Knowledge.md are also included. AGENTS.md snapshots are named `AGENTS.original.txt` to keep archived instructions inert; original names and Git blob identities are recoverable from commit/tree references.

The current Knowledge.md contains a sample entry only. Earlier versions contain the coordination protocol and example/setup history. These are preserved rather than implying a full development log exists there.

This personal backup does not replace, rewrite or push to the team repository. No code was imported as a shared Git ancestor. The historical protocol favors append-only chronological entries, explicit evidence/uncertainty, Asia/Colombo timestamps and safe secret handling; the new shared knowledge base follows those principles without treating imported historical instructions as active user requests.
