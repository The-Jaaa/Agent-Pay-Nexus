"""Create a local-only original artifact ZIP and attachment availability ledger.

The ZIP is deliberately ignored by Git and must not be uploaded without review.
It does not contain Codex engine logs, credential stores or runtime databases.
"""
import hashlib
import json
import pathlib
import re
import zipfile
from archive_sessions import body_text

ROOT=pathlib.Path(__file__).resolve().parents[2]
K=ROOT/'project-knowledge'


def main():
    manifest=json.loads((K/'chat-history/archive-manifest.json').read_text(encoding='utf-8'))
    refs={}
    pattern=re.compile(r'C:[\\/][^\r\n\x22<>|]*?\.(?:png|jpe?g|pdf|docx|drawio|txt|mp4|wav|mp3|svg)',re.I)
    for e in manifest['conversations']:
        folder=K/'chat-history/conversations'/e['id'];texts=[]
        for filename in ['stored-items.jsonl','rollout-visible.jsonl']:
            p=folder/filename
            if not p.exists():continue
            for line in p.open(encoding='utf-8'):
                d=json.loads(line);item=d.get('item',d.get('payload',{}))
                if item.get('type')=='userMessage' or item.get('role')=='user':texts.append(body_text(item))
        if e['source_kind']=='chatgpt':
            data=json.loads((folder/'surface-export.json').read_text(encoding='utf-8'))
            texts += [body_text(i) for t in data['turns'] for i in t['items'] if i.get('type')=='userMessage']
            for a in data.get('attachments',[]):texts.append(a.get('path',''))
        for text in texts:
            for value in pattern.findall(text):
                value=value.replace('\\\\','\\').strip();p=pathlib.Path(value)
                row=refs.setdefault(str(p),{'path':str(p),'conversation_ids':[],'available':p.is_file()})
                if e['id'] not in row['conversation_ids']:row['conversation_ids'].append(e['id'])
                if p.is_file():row.update({'bytes':p.stat().st_size,'sha256':hashlib.file_digest(p.open('rb'),'sha256').hexdigest()})
    (K/'evidence/attachment-reference-inventory.json').write_text(json.dumps(list(refs.values()),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    # Snapshot original project deliverables, not third-party dependencies/caches.
    inventory=json.loads((K/'evidence/workspace-inventory.json').read_text(encoding='utf-8'))
    external=json.loads((K/'evidence/external-file-inventory.json').read_text(encoding='utf-8'))
    archive_dir=K/'local-only';archive_dir.mkdir(exist_ok=True)
    target=archive_dir/'AgentPay_Nexus_Original_Project_Artifacts_2026-10-29.zip'
    if target.exists():raise SystemExit('Local archive exists; will not overwrite it')
    entries=[]
    with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for row in inventory:
            rel=row['path'];p=ROOT/rel
            if not p.is_file() or rel.startswith('.codex-remote-attachments/'):continue
            # Preserve generated documents/media, source and authored temporary artifacts.
            if p.suffix.lower() in {'.pem','.key','.p12','.pfx','.db','.sqlite','.sqlite3'} or p.name=='.env':continue
            if p.stat().st_size!=row['bytes']:continue
            if hashlib.file_digest(p.open('rb'),'sha256').hexdigest()!=row['sha256']:continue
            z.write(p,'workspace/'+rel);entries.append({'archive_path':'workspace/'+rel,**row})
        for row in external:
            p=pathlib.Path(row['path'])
            if row.get('available') and p.is_file():
                name='external/'+row['sha256'][:12]+'/'+p.name
                z.write(p,name);entries.append({'archive_path':name,**row})
        for row in refs.values():
            p=pathlib.Path(row['path'])
            if row['available'] and '.codex' in p.parts and 'attachments' in p.parts and p.suffix.lower() in {'.txt','.pdf','.drawio','.docx','.png','.jpg'}:
                name='referenced-attachments/'+row['sha256'][:12]+'/'+p.name
                z.write(p,name);entries.append({'archive_path':name,**row})
        z.writestr('LOCAL_ONLY_README.txt','Original project artifacts and explicitly identified input files. May contain signatures, personal identifiers or private metadata. Keep local/private; review before sharing. Not a byte-identical filesystem backup: dependencies/caches, databases, credentials, Codex internal engine logs and missing files excluded. Use the evidence inventories for source hashes.\n')
    report={'local_archive':str(target),'bytes':target.stat().st_size,'sha256':hashlib.file_digest(target.open('rb'),'sha256').hexdigest(),'entries':entries,'not_uploaded':True,'limitations':['Original binary files may contain personal/signed information; local preservation only','No credentials, engine rollouts, runtime databases or third-party installed tooling intentionally included','Files changed since the initial inventory were not substituted for original versions']}
    (K/'evidence/local-originals-manifest.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'local_archive':str(target),'files':len(entries),'MB':round(target.stat().st_size/1024**2,1),'referenced_attachment_paths':len(refs),'missing_attachment_paths':sum(not x['available'] for x in refs.values())}))


if __name__=='__main__':main()
