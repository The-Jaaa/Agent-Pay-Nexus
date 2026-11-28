"""Scan intended Git files without displaying matched secrets; verify archive counts.

--sanitize applies privacy filters only to new project-knowledge evidence copies.
Existing application/scripts/tools are never modified by this program.
"""
import argparse
import base64
import collections
import hashlib
import html
import json
import pathlib
import re
import subprocess
import sys
import urllib.parse
import xml.etree.ElementTree as ET
import zlib
from archive_sessions import Sanitizer, RULES, body_text

ROOT=pathlib.Path(__file__).resolve().parents[2]
K=ROOT/'project-knowledge'


def intended_files():
    p=subprocess.run(['git','ls-files','--cached','--others','--exclude-standard','-z'],cwd=ROOT,capture_output=True,check=True)
    return sorted(set(p.stdout.decode('utf-8').split('\0'))-{''})


def scan_patterns():
    return [(label,pattern) for label,pattern in RULES if label not in {'student-id','credential-url'}]+[
        ('private-key-any',re.compile(r'-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----')),
        ('aws-secret',re.compile(r'(?i)aws_secret_access_key\s*[=:]\s*[\x22\x27]?[A-Za-z0-9/+]{40}')),
        ('google-api-key',re.compile(r'\bAIza[0-9A-Za-z_-]{30,}\b')),
        ('slack-token',re.compile(r'\bxox[baprs]-[A-Za-z0-9-]{20,}\b')),
    ]


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--sanitize',action='store_true');args=ap.parse_args()
    sanitizer=Sanitizer();changed=[];failures=[]
    # Additional archive-only filters for fields not represented by provider prefixes.
    access=re.compile(r'(?i)((?:[?&]|&amp;)(?:invitationId|access_token|refresh_token|signature|sig|api_key|X-Amz-Signature|X-Amz-Credential)=)[^\s&#\x22<>\\)\]]+')
    assignment=re.compile(r'(?i)((?:[\x22\x27])?(?:api[_-]?key|access_token|refresh_token|client_secret|password|authorization|cookie|set-cookie)(?:[\x22\x27])?\s*[:=]\s*[\x22\x27])([^\x22\x27\r\n]{16,})([\x22\x27])')
    allowed_threads=set(e['id'] for e in json.loads((K/'chat-history/archive-manifest.json').read_text(encoding='utf-8'))['conversations'])
    discovery_redactions=collections.Counter()
    def redact(value):
        value=sanitizer.string(value)
        value=access.sub(lambda m:m[1]+'[REDACTED:access-link]',value)
        def repl(m):
            v=m[2]
            if any(x in v.lower() for x in ['demo','test','example','placeholder','replace','redacted','change-me','getenv','os.environ','process.env']):return m[0]
            # Actual opaque credentials; not ordinary code expressions/descriptions.
            if re.fullmatch(r'[A-Za-z0-9_./+=~-]{16,}',v):
                sanitizer.counts['opaque-credential-assignment']+=1
                return m[1]+'[REDACTED:credential-value]'+m[3]
            return m[0]
        value=assignment.sub(repl,value)
        value=re.sub(r'(https://(?:www\.)?canva\.com/design/[^/\s]+/)[A-Za-z0-9_-]{10,}(/edit)',lambda m:m[1]+'[REDACTED:access-link]'+m[2],value)
        return value
    def redact_tree(value):
        if isinstance(value,str):
            if value.startswith(('{','[')):
                try:
                    parsed=json.loads(value)
                    if isinstance(parsed,(dict,list)):return json.dumps(redact_tree(parsed),ensure_ascii=False)
                except (ValueError,RecursionError):pass
            return redact(value)
        if isinstance(value,list):return [redact_tree(x) for x in value]
        if isinstance(value,dict):
            value=dict(value)
            for key in ['threads','pinnedThreads']:
                if key in value and isinstance(value[key],list):
                    old=value[key];value[key]=[x for x in old if isinstance(x,dict) and x.get('id',x.get('threadId')) in allowed_threads]
                    discovery_redactions['unrelated-thread-metadata']+=len(old)-len(value[key])
            if 'projects' in value and isinstance(value['projects'],list) and any(isinstance(x,dict) and 'projectKind' in x for x in value['projects']):
                old=value['projects'];value['projects']=[x for x in old if x.get('projectId') in {'596066eb-46a3-4016-aa7c-19a0571abb55','e5656cf2-e56e-4c6d-a5a7-43492ffedaaa'}]
                discovery_redactions['unrelated-project-metadata']+=len(old)-len(value['projects'])
            if 'sections' in value and 'sidebarPreferences' in value:
                value.pop('sections',None);discovery_redactions['unrelated-sidebar-order']+=1
            return {k:redact_tree(v) for k,v in value.items()}
        return value
    if args.sanitize:
        for p in K.rglob('*'):
            if not p.is_file() or 'local-only' in p.parts or 'tools' in p.relative_to(K).parts:continue
            try:old=p.read_text(encoding='utf-8')
            except UnicodeDecodeError:continue
            if p.suffix.lower()=='.jsonl':
                new=''.join(json.dumps(redact_tree(json.loads(line)),ensure_ascii=False)+'\n' for line in old.splitlines() if line.strip())
            elif p.suffix.lower()=='.json':
                new=json.dumps(redact_tree(json.loads(old)),ensure_ascii=False,indent=2)+'\n'
            else:new=redact(old)
            # Scan the XML inside compressed editable diagram pages, too.
            if p.suffix.lower()=='.drawio':
                try:
                    tree=ET.fromstring(new);modified=False
                    for node in tree.findall('diagram'):
                        if len(node)==0 and node.text and node.text.strip():
                            raw=zlib.decompress(base64.b64decode(node.text.strip()),-15).decode('utf-8')
                            decoded=urllib.parse.unquote(raw);clean=redact(decoded)
                            if clean!=decoded:
                                enc=urllib.parse.quote(clean,safe="~()*!.'-").encode();compress=zlib.compressobj(wbits=-15)
                                node.text=base64.b64encode(compress.compress(enc)+compress.flush()).decode();modified=True
                    if modified:new=ET.tostring(tree,encoding='unicode')
                except (ET.ParseError,ValueError,zlib.error):pass
            if new!=old:p.write_text(new,encoding='utf-8',newline='\n');changed.append(p.relative_to(ROOT).as_posix())
    files=intended_files();findings=[];personal=[];sizes=[]
    patterns=scan_patterns()
    for rel in files:
        p=ROOT/rel
        if not p.exists():continue
        sizes.append((p.stat().st_size,rel))
        try:text=p.read_text(encoding='utf-8')
        except UnicodeDecodeError:
            failures.append({'path':rel,'reason':'non-text file requires separate review'});continue
        for label,pattern in patterns:
            for m in pattern.finditer(text):
                match=m.group()
                # Known dependency author/support emails are retained package metadata,
                # but not conversational contacts. Noreply Git commit identity is intentional.
                if label=='email' and ('package-lock.json' in rel or match.endswith('@users.noreply.github.com')):continue
                if label=='email' and any(x in match for x in ['example.com','example.org','example.net']):continue
                if label=='email' and re.fullmatch(r'[nrt]\+?@(?:app|router)\.(?:get|post|put|patch|delete|head|options)',match):continue
                # Regex source definitions are not actual secret values.
                if rel.startswith('project-knowledge/tools/'):continue
                line=text.count('\n',0,m.start())+1
                findings.append({'path':rel,'line':line,'kind':label,'match_sha256':hashlib.sha256(match.encode()).hexdigest()})
                if sum(x['path']==rel and x['kind']==label for x in findings)>30:break
        ids=len(re.findall(r'\b24\d{4}[A-Z]\b',text))
        if ids and not rel.startswith('project-knowledge/'):
            personal.append({'path':rel,'student_identifiers':ids,'disposition':'Original project authorship metadata retained in private source; no source edits'})
    # Verify complete captured visible record counts against per-stream metadata.
    m=json.loads((K/'chat-history/archive-manifest.json').read_text(encoding='utf-8'));checks=[]
    for e in m['conversations']:
        folder=K/'chat-history/conversations'/e['id']
        if e['source_kind']=='codex':
            for name,stream in [('rollout-visible.jsonl','rollout'),('stored-items.jsonl','stored_items')]:
                p=folder/name
                if not p.exists():continue
                count=collections.Counter();bad=0
                for line in p.open(encoding='utf-8'):
                    try:d=json.loads(line)
                    except ValueError:bad+=1;continue
                    item=d.get('payload',d.get('item',{}));count[item.get('type','unknown')]+=1
                expected={k:v for k,v in e['counts'][stream].items() if k not in {'engine_events_excluded','internal_items_excluded','malformed_lines'}}
                checks.append({'id':e['id'],'file':name,'records':sum(count.values()),'invalid_json_lines':bad,'expected_counts_match':dict(count)==expected})
        else:
            data=json.loads((folder/'surface-export.json').read_text(encoding='utf-8'))
            checks.append({'id':e['id'],'file':'surface-export.json','turns':len(data['turns']),'pagination_exhausted':not data['page']['hasMore'],'expected_counts_match':sum(len(t['items']) for t in data['turns'])==e['messages']})
    original=json.loads((K/'evidence/workspace-inventory.json').read_text(encoding='utf-8'));source_changes=[]
    for row in original:
        if row['path'].startswith(('agentpay-nexus/backend/app/','agentpay-nexus/backend/tests/','agentpay-nexus/frontend/src/','scripts/','tools/')):
            p=ROOT/row['path']
            if p.exists() and hashlib.file_digest(p.open('rb'),'sha256').hexdigest()!=row['sha256']:source_changes.append(row['path'])
    # Update copy manifest with any explicit second-pass privacy transformations.
    copy_path=K/'evidence/artifact-copy-manifest.json';copies=json.loads(copy_path.read_text(encoding='utf-8'))
    for row in copies:
        p=ROOT/row['archive'];row['archive_sha256']=hashlib.file_digest(p.open('rb'),'sha256').hexdigest();row['privacy_transformed']=row['archive_sha256']!=row['source_sha256']
    copy_path.write_text(json.dumps(copies,indent=2)+'\n',encoding='utf-8')
    report={'intended_git_files':len(files),'intended_bytes':sum(s[0] for s in sizes),'largest_files':[{'path':p,'bytes':n} for n,p in sorted(sizes,reverse=True)[:15]],'potential_secret_or_contact_findings':findings,'binary_review_needed':failures,'original_source_authorship_metadata':personal,'archive_count_checks':checks,'source_changes':source_changes,'second_pass_changed_files':changed,'second_pass_redaction_counts':dict(sanitizer.counts),'discovery_metadata_redactions':dict(discovery_redactions),'scan_limits':['Pattern scanning cannot prove absence of all secrets or private context','Known demo/test secrets and source authorship metadata are intentionally retained in the private repository','Original binary reports/media/runtime databases are excluded from Git','Archived historical external URLs are not dereferenced as part of the scan']}
    (K/'evidence/privacy-scan.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'files':len(files),'MB':round(report['intended_bytes']/1024**2,1),'findings':len(findings),'binary_review_needed':len(failures),'original_source_changes':source_changes,'archive_count_checks_pass':all(x['expected_counts_match'] for x in checks),'changed_evidence_copies':len(changed)}))
    for item in findings[:40]:print(json.dumps(item))


if __name__=='__main__':main()
