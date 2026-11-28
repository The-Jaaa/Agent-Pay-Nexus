"""Catalogue existing project artifacts; extract redacted searchable document text.

Does not alter originals or execute historical document-generation scripts.
"""
import collections
import csv
import hashlib
import json
import pathlib
import re
import shutil
import xml.etree.ElementTree as ET
import zipfile
from archive_sessions import Sanitizer, body_text, utc

ROOT = pathlib.Path(__file__).resolve().parents[2]
K = ROOT/'project-knowledge'
SKIP = {'node_modules', '__pycache__', '.git', '.venv', '.pytest_cache', 'pydeps', 'knowledge-test-deps', 'tools', 'video_tools'}
TEXT_EXT = {'.md','.json','.csv','.drawio','.svg','.srt','.txt','.py','.ps1','.js','.html','.css','.ts','.tsx','.toml','.yml','.yaml','.xml'}
san = Sanitizer()


def write(path, text):
    path.parent.mkdir(exist_ok=True, parents=True)
    path.write_text(text, encoding='utf-8', newline='\n')


def main():
    if (K/'evidence/workspace-inventory.json').exists():
        raise SystemExit('Initial evidence inventory already exists. Preserve it; use a dated destination for another capture.')
    manifest_file=K/'chat-history/archive-manifest.json'
    manifest=json.loads(manifest_file.read_text(encoding='utf-8'))
    # Add original ChatGPT surface records already captured with complete returned pagination.
    for path in sorted((K/'chat-history/conversations').glob('*/surface-export.json')):
        if any(e['id']==path.parent.name for e in manifest['conversations']):continue
        raw=path.read_text(encoding='utf-8'); data=san.clean(json.loads(raw))
        write(path,json.dumps(data,ensure_ascii=False,indent=2)+'\n')
        turns=sorted(data['turns'],key=lambda t:t.get('startedAt') or 0)
        lines=['# '+data['thread']['title'],'','Original messages returned by the chat surface, ordered by turn timestamp. Tool traces and attached file contents were not exposed by this surface.','']
        count=0
        for t in turns:
            for item in t.get('items',[]):
                count+=1;lines += ['## '+item['type']+' · '+str(t.get('startedAt'))+' · '+item['id'],'',body_text(item),'']
        write(path.parent/'transcript.md','\n'.join(lines))
        entry={'id':path.parent.name,'title':data['thread']['title'],'source_kind':'chatgpt','created_utc':utc(data['thread']['createdAt']),'updated_utc':utc(data['thread']['updatedAt']),'coverage':'All messages returned by chat surface; no further cursor; attachments/tool traces not included','messages':count,'turns':len(turns),'pagination_exhausted':not data['page']['hasMore'],'files':['surface-export.json','transcript.md'],'redactions':dict(san.counts)}
        write(path.parent/'metadata.json',json.dumps(entry,ensure_ascii=False,indent=2)+'\n');manifest['conversations'].append(entry)
    manifest['related_chatgpt_conversations']=sum(e['source_kind']=='chatgpt' for e in manifest['conversations'])
    manifest['archived_conversation_count']=len(manifest['conversations'])
    write(manifest_file,json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
    # Preserve paths/hashes for every original workspace artifact, excluding dependencies/caches.
    inventory=[]; candidates=[]
    for dirname in ['agentpay-nexus','scripts','tools','output','tmp','.codex-remote-attachments']:
        for path in (ROOT/dirname).rglob('*'):
            if not path.is_file():continue
            rel=path.relative_to(ROOT)
            if any(part in SKIP for part in rel.parts[1:-1]):continue
            if path.suffix.lower() in {'.pyc','.exe','.dll','.node','.db','.map','.tsbuildinfo'}:continue
            record={'path':rel.as_posix(),'bytes':path.stat().st_size,'sha256':hashlib.file_digest(path.open('rb'),'sha256').hexdigest()}
            inventory.append(record)
            if dirname in {'output','tmp'} and path.suffix.lower() in {'.pdf','.docx'}:candidates.append(path)
    # Explicitly referenced project proposals and text attachments outside the workspace.
    external=set()
    for path in (K/'chat-history/conversations').glob('*/transcript.md'):
        text=path.read_text(encoding='utf-8')
        for line in text.splitlines():
            if line.startswith('## ') and ': C:' in line:
                value=line.split(': ',1)[1].strip()
                p=pathlib.Path(value)
                if p.suffix.lower() in {'.pdf','.docx','.drawio','.txt'}:external.add(p)
    for directory in [pathlib.Path.home()/'Desktop',pathlib.Path.home()/'Downloads']:
        if directory.exists():
            for pattern in ['*AgentOps*','*AgentPay*','*agentpay*','*AgentOps*']:
                external.update(p for p in directory.glob(pattern) if p.is_file() and p.suffix.lower() in {'.pdf','.docx','.drawio','.txt'})
    external_rows=[]
    for path in sorted(external):
        row={'path':str(path),'available':path.is_file()}
        if path.is_file():
            row.update({'bytes':path.stat().st_size,'sha256':hashlib.file_digest(path.open('rb'),'sha256').hexdigest()})
            if path.suffix.lower() in {'.pdf','.docx'}:candidates.append(path)
            elif path.suffix.lower() in {'.txt','.drawio'}:
                target=K/'supporting-artifacts/external-text'/f'{row["sha256"][:12]}-{path.name}'
                text=path.read_text(encoding='utf-8',errors='replace');write(target,san.string(text));row['archive']=target.relative_to(ROOT).as_posix()
        external_rows.append(row)
    write(K/'evidence/workspace-inventory.json',json.dumps(inventory,indent=2)+'\n')
    write(K/'evidence/external-file-inventory.json',json.dumps(external_rows,ensure_ascii=False,indent=2)+'\n')
    # Text extraction is a semantic backup, not a claim of layout/media fidelity.
    from pypdf import PdfReader
    seen={};document_rows=[]
    for path in sorted(set(candidates)):
        digest=hashlib.file_digest(path.open('rb'),'sha256').hexdigest()
        row={'source_path':str(path),'sha256':digest,'format':path.suffix.lower()}
        if digest in seen:row['text_archive']=seen[digest];row['duplicate_bytes']=True;document_rows.append(row);continue
        try:
            if path.suffix.lower()=='.pdf':
                reader=PdfReader(path)
                text='\n\n'.join(f'## Page {i+1}\n\n'+(p.extract_text() or '') for i,p in enumerate(reader.pages))
                row.update({'pages':len(reader.pages),'signature_fields':sum(1 for f in (reader.get_fields() or {}).values() if str(f.get('/FT'))=='/Sig')})
            else:
                with zipfile.ZipFile(path) as z:
                    parts=[]
                    for name in z.namelist():
                        if re.fullmatch(r'word/(?:document|footnotes|endnotes|comments|header\d*|footer\d*)\.xml',name):
                            tree=ET.fromstring(z.read(name));ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
                            parts += ['## '+name] + [''.join(p.itertext()) for p in tree.findall('.//w:p',ns)]
                    text='\n\n'.join(parts)
                    row['embedded_media_files']=sum(n.startswith('word/media/') for n in z.namelist())
            target=K/'supporting-artifacts/document-text'/f'{digest[:12]}-{path.stem}.md'
            write(target,'# '+path.name+'\n\nSource SHA-256: `'+digest+'`\n\nExtracted text only. Original layout, embedded images, signatures and binary attachments are not reproduced. Original remains at its source path.\n\n'+san.string(text)+'\n')
            row['text_archive']=target.relative_to(ROOT).as_posix();row['extracted_characters']=len(text);seen[digest]=row['text_archive']
        except Exception as e:row['extraction_error']=type(e).__name__+': '+str(e)
        document_rows.append(row)
    write(K/'evidence/document-inventory.json',json.dumps(document_rows,ensure_ascii=False,indent=2)+'\n')
    # Snapshot mutable/generated plain text and diagram history without changing originals.
    copied=[]
    for record in inventory:
        p=ROOT/record['path']
        if p.parts[len(ROOT.parts)] not in {'output','tmp'}:continue
        if p.suffix.lower() not in TEXT_EXT or p.name in {'package-lock.json','pnpm-lock.yaml'}:continue
        target=K/'supporting-artifacts/workspace-text'/record['path']
        write(target,san.string(p.read_text(encoding='utf-8',errors='replace')))
        copied.append({'source':record['path'],'archive':target.relative_to(ROOT).as_posix(),'source_sha256':record['sha256'],'archive_sha256':hashlib.file_digest(target.open('rb'),'sha256').hexdigest()})
    write(K/'evidence/artifact-copy-manifest.json',json.dumps(copied,indent=2)+'\n')
    write(K/'evidence/extraction-redactions.json',json.dumps(dict(san.counts),indent=2)+'\n')
    print(json.dumps({'workspace_files_catalogued':len(inventory),'external_files_catalogued':len(external_rows),'document_paths':len(document_rows),'unique_document_texts':len(seen),'plain_text_artifacts_preserved':len(copied),'extraction_errors':sum('extraction_error'in r for r in document_rows)}))


if __name__=='__main__':main()
