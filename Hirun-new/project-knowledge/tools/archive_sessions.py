"""Recover project conversations from read-only local Codex stores.

Exports original visible message/tool fields, not model reasoning or engine prompts.
Never reads auth.json, browser profiles, credential stores or unrelated chat bodies.
Run once into an empty destination; later snapshots should use a dated directory.
"""
import argparse
import collections
import datetime as dt
import hashlib
import json
import pathlib
import re
import sqlite3

PROJECT_ID = '596066eb-46a3-4016-aa7c-19a0571abb55'
EXCLUDED = {
    '01a028ab-8e2b-78f2-bf9e-9855eab42cb6': 'Unrelated disk cleanup; body not exported',
    '01a05dde-c9e3-76d3-a942-2d75714e705b': 'Unrelated IN2311 assignment; body not exported',
    '01a077e6-a9d0-7291-9f9e-372a1aa32c1c': 'Unrelated answer/PDF request; body not exported',
}
CURRENT = '01a18442-4442-77f2-9dfe-cd35b1209eb0'
RULES = [
    ('private-key', re.compile(r'-----BEGIN [A-Z ]*PRIVATE KEY-----.*?-----END [A-Z ]*PRIVATE KEY-----', re.S)),
    ('provider-token', re.compile(r'\b(?:github_pat_[A-Za-z0-9_]{20,}|gh[pousr]_[A-Za-z0-9_]{20,}|sk-(?:proj-|svcacct-)?[A-Za-z0-9_-]{20,}|AKIA[A-Z0-9]{16})\b')),
    ('bearer', re.compile(r'(?i)\bBearer\s+[A-Za-z0-9_.~+/-]{20,}')),
    ('jwt', re.compile(r'\beyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\b')),
    ('access-link', re.compile(r'(?i)(?<=[?&])(?:invitationId|access_token|refresh_token|token|signature|sig|api_key|key|X-Amz-Signature|X-Amz-Credential)=[^\s&#"<>\\)\]]+')),
    ('email', re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b')),
    ('student-id', re.compile(r'\b24\d{4}[A-Z]\b')),
    ('phone', re.compile(r'(?<![A-Za-z0-9])(?:\+94[ -]?|0)7\d(?:[ -]?\d){7}(?![A-Za-z0-9])')),
    ('credential-url', re.compile(r'(?i)(?:postgres(?:ql)?(?:\+psycopg)?|mysql|mongodb(?:\+srv)?)://[^\s"<>]+:[^\s"<>]+@')),
]


def utc(value):
    return dt.datetime.fromtimestamp(value, dt.timezone.utc).isoformat() if value is not None else None


def norm(value):
    return str(value).removeprefix('\\\\?\\').replace('\\', '/').rstrip('/').lower()


def sha(data):
    return hashlib.sha256(data).hexdigest()


class Sanitizer:
    def __init__(self):
        self.counts = collections.Counter()
        self.omitted = collections.Counter()

    def string(self, value):
        # Preserve nested JSON structure while suppressing internal reasoning fields.
        if value.startswith(('{', '[')):
            try:
                parsed = json.loads(value)
                if isinstance(parsed, (dict, list)):
                    return json.dumps(self.clean(parsed), ensure_ascii=False)
            except (ValueError, RecursionError):
                pass
        for label, pattern in RULES:
            def replace(match):
                # Escaped source newlines before FastAPI decorators are not email.
                if label=='email' and re.fullmatch(r'[nrt]\+?@(?:app|router)\.(?:get|post|put|patch|delete|head|options)',match.group()):return match.group()
                self.counts[label] += 1
                return '[REDACTED:' + label + ']'
            value = pattern.sub(replace, value)
        # Inline binary data cannot be safely inspected as a text archive.
        def binary(match):
            self.omitted['inline-media'] += 1
            return '[INLINE MEDIA OMITTED sha256=' + sha(match.group().encode()) + ']'
        value = re.sub(r'data:(?:image|audio|video)/[^;\s]+;base64,[A-Za-z0-9+/=]+', binary, value)
        return value

    def clean(self, value):
        if isinstance(value, str):
            return self.string(value)
        if isinstance(value, list):
            return [self.clean(v) for v in value if not self.internal(v)]
        if isinstance(value, dict):
            if self.internal(value):
                self.omitted['internal-item'] += 1
                return {'archive_note': 'Internal engine context/reasoning omitted'}
            out = {}
            for k, v in value.items():
                if k in {'encrypted_content', 'realtimes', 'instructions', 'developer_instructions', 'user_instructions', 'memoryCitation'}:
                    self.omitted[k] += 1
                    continue
                if k in {'data', 'blob'} and isinstance(v, str) and len(v) > 10000:
                    out[k] = '[BINARY OMITTED sha256=' + sha(v.encode()) + ']'
                    self.omitted['binary'] += 1
                else:
                    out[k] = self.clean(v)
            return out
        return value

    @staticmethod
    def internal(v):
        return isinstance(v, dict) and ((isinstance(v.get('type'),str) and v.get('type') in {'reasoning', 'contextCompaction'}) or (isinstance(v.get('role'),str) and v.get('role') in {'system', 'developer'}) or v.get('channel') == 'analysis')


def body_text(item):
    if item.get('type') == 'agentMessage':
        return item.get('text', '')
    if item.get('type') == 'userMessage' or item.get('type') == 'message':
        return '\n\n'.join(c.get('text', c.get('url', '[non-text content]')) for c in item.get('content', []) if isinstance(c, dict))
    return ''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--codex-home', type=pathlib.Path, default=pathlib.Path.home()/'.codex')
    ap.add_argument('--workspace', type=pathlib.Path, default=pathlib.Path.cwd())
    ap.add_argument('--append-thread', help='Explicit related thread discovered outside the workspace; appends a new entry without replacing existing entries')
    args = ap.parse_args()
    root = args.workspace / 'project-knowledge'
    dest = root/'chat-history'/'conversations'
    dest.mkdir(parents=True, exist_ok=True)
    manifest_path = root/'chat-history'/'archive-manifest.json'
    if manifest_path.exists() and not args.append_thread:
        raise SystemExit('Archive exists. Keep the original snapshot; use a dated copy for another run.')
    db = sqlite3.connect(f'file:{(args.codex_home/"state_5.sqlite").as_posix()}?mode=ro', uri=True)
    db.row_factory = sqlite3.Row
    hist = sqlite3.connect(f'file:{(args.codex_home/"thread_history_1.sqlite").as_posix()}?mode=ro', uri=True)
    hist.row_factory = sqlite3.Row
    rows = [dict(r) for r in db.execute('select * from threads') if norm(r['cwd']) == norm(args.workspace) or r['project_id'] == PROJECT_ID]
    if args.append_thread:
        rows = [dict(r) for r in db.execute('select * from threads where id=?', (args.append_thread,))]
        if len(rows)!=1:raise SystemExit('Explicit thread not found')
    rows.sort(key=lambda r: (r['created_at'], r['id']))
    manifest = {'snapshot_utc': dt.datetime.now(dt.timezone.utc).isoformat(), 'date_local': '2026-10-29', 'timezone': 'Asia/Colombo', 'workspace': str(args.workspace), 'discovered_workspace_sessions': len(rows), 'conversations': [], 'excluded_workspace_sessions': [], 'limitations': ['No guarantee of other accounts/devices/cloud/deleted sessions', 'Not byte-identical engine rollouts: internal prompts/reasoning, duplicated telemetry and inline binary media omitted', 'Original message and tool text retained subject to recorded redactions', 'Current conversation is an in-progress snapshot', 'SQLite projections may contain replacement characters or already-truncated tool output']}
    if args.append_thread:
        manifest=json.loads(manifest_path.read_text(encoding='utf-8'))
        if any(e['id']==args.append_thread for e in manifest['conversations']):raise SystemExit('Thread already archived; original entry retained')
        manifest.setdefault('additional_related_codex_sessions',[]).append(args.append_thread)
    for row in rows:
        tid = row['id']
        title = row.get('name') or row['title']
        if tid in EXCLUDED:
            manifest['excluded_workspace_sessions'].append({'id': tid, 'title': title, 'reason': EXCLUDED[tid]})
            continue
        folder = dest/tid
        folder.mkdir(exist_ok=True)
        san = Sanitizer()
        path = pathlib.Path(row['rollout_path'])
        entry = {'id': tid, 'title': title, 'created_utc': utc(row['created_at']), 'updated_utc': utc(row['updated_at']), 'source_kind': 'codex', 'raw_rollout_available': path.exists(), 'snapshot_in_progress': tid == CURRENT, 'files': [], 'counts': {}}
        if args.append_thread:
            entry['association']='Explicit AgentOps Team 30/AP2 proposal content in metadata; separate SE workspace'
            entry['additional_snapshot_utc']=dt.datetime.now(dt.timezone.utc).isoformat()
        messages = []
        if path.exists():
            # Read once, to the byte cutoff fixed before export; never chase this session's growing log.
            raw = path.read_bytes()
            entry.update({'source_rollout_filename': path.name, 'source_bytes': len(raw), 'source_sha256': sha(raw)})
            counts = collections.Counter()
            with (folder/'rollout-visible.jsonl').open('w', encoding='utf-8', newline='\n') as out:
                for ordinal, line in enumerate(raw.splitlines(), 1):
                    try:
                        event = json.loads(line)
                    except (ValueError, UnicodeDecodeError):
                        counts['malformed_lines'] += 1
                        continue
                    if event.get('type') != 'response_item':
                        counts['engine_events_excluded'] += 1
                        continue
                    p = event.get('payload', {})
                    if san.internal(p):
                        counts['internal_items_excluded'] += 1
                        continue
                    record = san.clean({'archive_source_line': ordinal, **event})
                    out.write(json.dumps(record, ensure_ascii=False) + '\n')
                    counts[p.get('type', 'unknown')] += 1
                    if p.get('type') == 'message' and p.get('role') in {'user', 'assistant'}:
                        messages.append({'origin': 'rollout', 'ordinal': ordinal, 'timestamp': event.get('timestamp'), 'role': p['role'], 'item': record['payload']})
            entry['counts']['rollout'] = dict(counts)
            entry['files'].append('rollout-visible.jsonl')
        # Always preserve DB projection too: some rolled sessions retain earlier messages here.
        counts = collections.Counter()
        with (folder/'stored-items.jsonl').open('w', encoding='utf-8', newline='\n') as out:
            for r in hist.execute('select * from thread_items where thread_id=? order by rollout_ordinal,item_id', (tid,)):
                d = dict(r)
                item = json.loads(d.pop('item_json'))
                if san.internal(item):
                    counts['internal_items_excluded'] += 1
                    continue
                record = san.clean({**d, 'item': item})
                out.write(json.dumps(record, ensure_ascii=False) + '\n')
                counts[item.get('type', 'unknown')] += 1
                if item.get('type') in {'userMessage', 'agentMessage'}:
                    messages.append({'origin': 'stored-items', 'ordinal': r['rollout_ordinal'], 'timestamp': utc(r['created_at_ms']/1000) if r['created_at_ms'] else None, 'role': 'user' if item['type']=='userMessage' else 'assistant', 'item': record['item']})
        entry['counts']['stored_items'] = dict(counts)
        entry['files'].append('stored-items.jsonl')
        # Separate original streams avoid fabricating a shared ordering across migrations.
        with (folder/'transcript.md').open('w', encoding='utf-8', newline='\n') as out:
            out.write('# ' + san.string(title).replace('\n', ' ') + '\n\n')
            out.write('ID: `' + tid + '`\n\nEach stream is in its original recorded order. Streams overlap; do not count their duplicate messages as separate turns. JSONL files retain tool calls/results and structured metadata.\n')
            for origin in ['rollout','stored-items']:
                out.write('\n## ' + origin + ' stream\n')
                for m in [m for m in messages if m['origin']==origin]:
                    out.write('\n### ' + m['role'] + ' · record ' + str(m['ordinal']) + ' · ' + str(m['timestamp']) + '\n\n' + body_text(m['item']) + '\n')
        entry['files'].append('transcript.md')
        entry['redactions'] = dict(san.counts)
        entry['omissions'] = dict(san.omitted)
        entry['messages_by_stream'] = dict(collections.Counter(m['origin'] for m in messages))
        entry['coverage'] = 'Visible rollout plus stored item projection' if path.exists() else 'Stored item projection only; original rollout missing'
        entry = san.clean(entry)
        (folder/'metadata.json').write_text(json.dumps(entry, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
        manifest['conversations'].append(entry)
        print(tid, san.string(title).splitlines()[0][:90], entry['messages_by_stream'], entry['coverage'])
    manifest['archived_conversation_count']=len(manifest['conversations'])
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print('Manifest:',manifest_path)


if __name__ == '__main__':
    main()
