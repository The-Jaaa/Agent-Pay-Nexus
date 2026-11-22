"""Append dated, redacted conversation snapshots without replacing the October archive."""
from __future__ import annotations

import collections
import datetime as dt
import hashlib
import json
import pathlib
import sys

from archive_sessions import Sanitizer, body_text


ROOT = pathlib.Path(__file__).resolve().parents[2]
SUPPLEMENT = ROOT / "project-knowledge/chat-history/supplements/2026-11-09"
CONVERSATIONS = ROOT / "project-knowledge/chat-history/conversations"
CODEX_HOME = pathlib.Path.home() / ".codex"


def write_json(path: pathlib.Path, value: object) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def codex_rollout(thread_id: str, cutoff: int, prior_hash: str | None, destination: pathlib.Path = SUPPLEMENT) -> dict:
    paths = list((CODEX_HOME / "sessions").rglob(f"*{thread_id}*.jsonl"))
    if len(paths) != 1:
        raise RuntimeError(f"Expected one rollout for {thread_id}; found {len(paths)}")
    source = paths[0]
    raw = source.read_bytes()  # Fixed snapshot; do not follow a growing active log.
    if cutoff and (sha(raw[:cutoff]) != prior_hash or raw[cutoff - 1:cutoff] != b"\n"):
        raise RuntimeError("Prior snapshot prefix mismatch or non-line-aligned cutoff")
    folder = destination / thread_id
    folder.mkdir(parents=True, exist_ok=True)
    sanitizer = Sanitizer()
    counts = collections.Counter()
    messages = []
    prefix_lines = raw[:cutoff].count(b"\n")
    records = []
    for ordinal, line in enumerate(raw[cutoff:].splitlines(), prefix_lines + 1):
        try:
            event = json.loads(line)
        except (ValueError, UnicodeDecodeError):
            counts["malformed_lines"] += 1
            continue
        if event.get("type") != "response_item":
            counts["engine_events_excluded"] += 1
            continue
        payload = event.get("payload", {})
        if sanitizer.internal(payload):
            counts["internal_items_excluded"] += 1
            continue
        record = sanitizer.clean({"archive_source_line": ordinal, **event})
        records.append(record)
        counts[payload.get("type", "unknown")] += 1
        if payload.get("type") == "message" and payload.get("role") in {"user", "assistant"}:
            messages.append((ordinal, event.get("timestamp"), payload["role"], record["payload"]))
    with (folder / "rollout-visible.jsonl").open("w", encoding="utf-8", newline="\n") as out:
        for record in records:
            out.write(json.dumps(record, ensure_ascii=False) + "\n")
    with (folder / "transcript.md").open("w", encoding="utf-8", newline="\n") as out:
        out.write(f"# {thread_id} — dated supplement\n\n")
        out.write("Original visible messages after the prior byte cutoff, in source line order. The JSONL also retains visible tool fields. Internal engine events and inline media are excluded.\n")
        for ordinal, timestamp, role, item in messages:
            out.write(f"\n## {role} · source line {ordinal} · {timestamp}\n\n{body_text(item)}\n")
    metadata = {
        "id": thread_id,
        "source_kind": "codex",
        "source_filename": source.name,
        "prior_snapshot_bytes": cutoff,
        "snapshot_bytes": len(raw),
        "source_sha256": sha(raw),
        "supplement_sha256": sha(raw[cutoff:]),
        "source_lines_after_cutoff": len(raw[cutoff:].splitlines()),
        "visible_records": len(records),
        "visible_messages": len(messages),
        "counts": dict(counts),
        "redactions": dict(sanitizer.counts),
        "omissions": dict(sanitizer.omitted),
        "captured_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "coverage": "Local original rollout visible records at a fixed byte cutoff; no engine reasoning or inline media",
    }
    write_json(folder / "metadata.json", metadata)
    return metadata


def chatgpt_surface(thread_id: str, raw_path: pathlib.Path) -> dict:
    data = json.loads(raw_path.read_text(encoding="utf-8"))
    if data["thread"]["id"] != thread_id or data["page"]["hasMore"]:
        raise RuntimeError("Unexpected ChatGPT thread or incomplete pagination")
    folder = CONVERSATIONS / thread_id
    if folder.exists():
        raise RuntimeError("Conversation already archived")
    folder.mkdir(parents=True)
    sanitizer = Sanitizer()
    clean = sanitizer.clean(data)
    write_json(folder / "surface-export.json", clean)
    messages = 0
    with (folder / "transcript.md").open("w", encoding="utf-8", newline="\n") as out:
        out.write(f"# {clean['thread']['title']}\n\nID: `{thread_id}`\n\n")
        out.write("Messages returned by the ChatGPT read surface, ordered from oldest to newest. Tool traces and attachment contents are not exposed by this surface.\n")
        for turn in reversed(clean["turns"]):
            for item in turn["items"]:
                if item["type"] not in {"userMessage", "agentMessage"}:
                    continue
                messages += 1
                role = "user" if item["type"] == "userMessage" else "assistant"
                content = item.get("text") or "\n\n".join(c.get("text", "[non-text content]") for c in item.get("content", []))
                out.write(f"\n## {role} · {turn.get('startedAt')} · {item.get('id')}\n\n{content}\n")
    metadata = {
        "id": thread_id,
        "title": clean["thread"]["title"],
        "source_kind": "chatgpt",
        "created_utc": dt.datetime.fromtimestamp(clean["thread"]["createdAt"], dt.timezone.utc).isoformat(),
        "updated_utc": dt.datetime.fromtimestamp(clean["thread"]["updatedAt"], dt.timezone.utc).isoformat(),
        "turns": len(clean["turns"]),
        "messages": messages,
        "pagination_exhausted": True,
        "source_surface": "codex_app.read_thread",
        "redactions": dict(sanitizer.counts),
        "omissions": dict(sanitizer.omitted),
        "coverage": "All messages returned by read surface; tool traces and attachments unavailable",
    }
    write_json(folder / "metadata.json", metadata)
    return metadata


def main() -> None:
    SUPPLEMENT.mkdir(parents=True, exist_ok=True)
    if "--append-merchant-story" in sys.argv:
        thread_id = "6ae06c67-94a8-83e8-88d7-94cfb1175573"
        metadata = chatgpt_surface(thread_id, ROOT / "project-knowledge/local-only/find-src-page-surface-raw.json")
        path = ROOT / "project-knowledge/chat-history/archive-manifest.json"
        manifest = json.loads(path.read_text(encoding="utf-8"))
        manifest["conversations"].append({
            "id": thread_id,
            "title": metadata["title"],
            "created_utc": metadata["created_utc"],
            "updated_utc": metadata["updated_utc"],
            "source_kind": "chatgpt",
            "files": ["surface-export.json", "transcript.md"],
            "turns": metadata["turns"],
            "messages": metadata["messages"],
            "coverage": metadata["coverage"],
            "redactions": metadata["redactions"],
        })
        manifest["archived_conversation_count"] = len(manifest["conversations"])
        write_json(path, manifest)
        print(json.dumps({"id": thread_id, "messages": metadata["messages"], "archived_conversations": manifest["archived_conversation_count"]}))
        return
    if "--redact-unrelated-current" in sys.argv:
        current_id = "01a1bd06-cae1-71f3-9164-7fbbce2652d8"
        folder = CONVERSATIONS / current_id
        path = folder / "rollout-visible.jsonl"
        rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
        markers = ("GTA 6 Missions Count", "DSA II", "Troubleshoot RDR2 freezing", "Sensitive Account Data Leak")
        redacted = 0
        for row in rows:
            payload = row.get("payload", {})
            output = payload.get("output")
            serialized = json.dumps(output, ensure_ascii=False) if output is not None else ""
            if payload.get("type") == "custom_tool_call_output" and any(m in serialized for m in markers):
                payload["output"] = [{"type": "input_text", "text": "[UNRELATED THREAD DISCOVERY/READ OUTPUT OMITTED sha256=" + sha(serialized.encode()) + "]"}]
                redacted += 1
        if redacted != 3:
            raise RuntimeError(f"Unexpected unrelated-output count: {redacted}")
        with path.open("w", encoding="utf-8", newline="\n") as out:
            for row in rows:
                out.write(json.dumps(row, ensure_ascii=False) + "\n")
        metadata_path = folder / "metadata.json"
        metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
        metadata["omissions"]["unrelated_thread_outputs"] = redacted
        write_json(metadata_path, metadata)
        manifest_path = ROOT / "project-knowledge/chat-history/archive-manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        entry = next(x for x in manifest["conversations"] if x["id"] == current_id)
        entry["omissions"]["unrelated_thread_outputs"] = redacted
        write_json(manifest_path, manifest)
        print(json.dumps({"unrelated_thread_outputs_omitted": redacted}))
        return
    if "--update-manifest" in sys.argv:
        path = ROOT / "project-knowledge/chat-history/archive-manifest.json"
        manifest = json.loads(path.read_text(encoding="utf-8"))
        current_id = "01a1bd06-cae1-71f3-9164-7fbbce2652d8"
        prompt_id = "6ae25d71-c8a8-83e8-a44d-a35cdf8458ff"
        if any(x["id"] in {current_id, prompt_id} for x in manifest["conversations"]):
            raise RuntimeError("New conversation already indexed")
        current = json.loads((CONVERSATIONS / current_id / "metadata.json").read_text(encoding="utf-8"))
        prompt = json.loads((CONVERSATIONS / prompt_id / "metadata.json").read_text(encoding="utf-8"))
        manifest["conversations"].extend([
            {
                "id": prompt_id,
                "title": prompt["title"],
                "created_utc": prompt["created_utc"],
                "updated_utc": prompt["updated_utc"],
                "source_kind": "chatgpt",
                "files": ["surface-export.json", "transcript.md"],
                "turns": prompt["turns"],
                "messages": prompt["messages"],
                "coverage": prompt["coverage"],
                "redactions": prompt["redactions"],
            },
            {
                "id": current_id,
                "title": "Back Up Project Knowledge",
                "created_utc": "2026-11-08T21:18:21+00:00",
                "source_kind": "codex",
                "raw_rollout_available": True,
                "snapshot_in_progress": True,
                "files": ["rollout-visible.jsonl", "transcript.md"],
                "counts": {"rollout": current["counts"]},
                "source_rollout_filename": current["source_filename"],
                "source_bytes": current["snapshot_bytes"],
                "source_sha256": current["source_sha256"],
                "coverage": current["coverage"],
                "redactions": current["redactions"],
                "omissions": current["omissions"],
            },
        ])
        old_id = "01a18442-4442-77f2-9dfe-cd35b1209eb0"
        supplement = json.loads((SUPPLEMENT / old_id / "metadata.json").read_text(encoding="utf-8"))
        manifest.setdefault("dated_supplements", []).append({
            "id": old_id,
            "path": "supplements/2026-11-09/" + old_id,
            "source_bytes_prior": supplement["prior_snapshot_bytes"],
            "source_bytes_complete": supplement["snapshot_bytes"],
            "source_sha256_complete": supplement["source_sha256"],
            "visible_records": supplement["visible_records"],
            "visible_messages": supplement["visible_messages"],
            "coverage": supplement["coverage"],
        })
        manifest["archived_conversation_count"] = len(manifest["conversations"])
        manifest["discovered_workspace_sessions"] = 13
        manifest["last_supplement_local_date"] = "2026-11-09"
        write_json(path, manifest)
        print(json.dumps({"archived_conversations": manifest["archived_conversation_count"], "dated_supplements": len(manifest["dated_supplements"])}))
        return
    if "--capture-current" in sys.argv:
        current_id = "01a1bd06-cae1-71f3-9164-7fbbce2652d8"
        if (CONVERSATIONS / current_id).exists():
            raise RuntimeError("Current chat snapshot already exists")
        result = codex_rollout(current_id, 0, None, CONVERSATIONS)
        result["snapshot_in_progress"] = True
        write_json(CONVERSATIONS / current_id / "metadata.json", result)
        print(json.dumps({"id": current_id, "visible_messages": result["visible_messages"], "snapshot_bytes": result["snapshot_bytes"]}))
        return
    old_id = "01a18442-4442-77f2-9dfe-cd35b1209eb0"
    old = json.loads((CONVERSATIONS / old_id / "metadata.json").read_text(encoding="utf-8"))
    results = [codex_rollout(old_id, old["source_bytes"], old["source_sha256"])]
    results.append(chatgpt_surface("6ae25d71-c8a8-83e8-a44d-a35cdf8458ff", ROOT / "project-knowledge/local-only/github-backup-prompt-surface-raw.json"))
    print(json.dumps([{"id": x["id"], "visible_messages": x.get("visible_messages", x.get("messages")), "redactions": x["redactions"]} for x in results]))


if __name__ == "__main__":
    main()
