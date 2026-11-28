"""Re-read the same captured record IDs/source lines to validate export fidelity.

Does not add later turns or replace an archive with a summary. Metadata records the
validation pass; original snapshot cutoff and selected record identities remain.
"""
import collections
import datetime as dt
import json
import pathlib
import sqlite3
from archive_sessions import Sanitizer, body_text

ROOT=pathlib.Path(__file__).resolve().parents[2]
K=ROOT/'project-knowledge'


def main():
    c=sqlite3.connect('file:'+str(pathlib.Path.home()/'.codex/thread_history_1.sqlite').replace('\\','/')+'?mode=ro',uri=True);c.row_factory=sqlite3.Row
    state=sqlite3.connect('file:'+str(pathlib.Path.home()/'.codex/state_5.sqlite').replace('\\','/')+'?mode=ro',uri=True);state.row_factory=sqlite3.Row
    m=json.loads((K/'chat-history/archive-manifest.json').read_text(encoding='utf-8'))
    for e in m['conversations']:
        if e['source_kind']!='codex':continue
        folder=K/'chat-history/conversations'/e['id'];s=Sanitizer();messages=[]
        p=folder/'stored-items.jsonl';old=[json.loads(l) for l in p.open(encoding='utf-8')];out=[]
        for record in old:
            row=c.execute('select * from thread_items where thread_id=? and item_id=?',(e['id'],record['item_id'])).fetchone()
            if row is None:
                candidates=c.execute('select * from thread_items where thread_id=? and rollout_ordinal=?',(e['id'],record['rollout_ordinal'])).fetchall()
                if len(candidates)!=1:raise RuntimeError('Original stored record not uniquely recoverable by ordinal')
                row=candidates[0]
            original=dict(row);original_item=json.loads(original.pop('item_json'));record=s.clean({**original,'item':original_item});item=record['item'];out.append(record)
            if item.get('type') in {'userMessage','agentMessage'}:
                timestamp=dt.datetime.fromtimestamp(record['created_at_ms']/1000,dt.timezone.utc).isoformat() if record.get('created_at_ms') else None
                messages.append(('stored-items',record['rollout_ordinal'],timestamp,'user' if item['type']=='userMessage' else 'assistant',item))
        p.write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in out),encoding='utf-8',newline='\n')
        p=folder/'rollout-visible.jsonl'
        if p.exists():
            selected={json.loads(l)['archive_source_line'] for l in p.open(encoding='utf-8')}
            source=state.execute('select rollout_path from threads where id=?',(e['id'],)).fetchone()['rollout_path']
            raw=pathlib.Path(source).read_bytes()[:e['source_bytes']];out=[]
            for i,line in enumerate(raw.splitlines(),1):
                if i not in selected:continue
                event=json.loads(line);record=s.clean({'archive_source_line':i,**event});out.append(record);item=record['payload']
                if item.get('type')=='message' and item.get('role') in {'user','assistant'}:messages.append(('rollout',i,event.get('timestamp'),item['role'],item))
            if len(out)!=len(selected):raise RuntimeError('Original source cutoff no longer contains selected records')
            p.write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in out),encoding='utf-8',newline='\n')
        lines=['# '+e['title'],'','ID: `'+e['id']+'`','','Each stream preserves its recorded order. Streams overlap; do not double-count duplicate messages. Structured files preserve tool calls/results and diffs.','']
        for stream in ['rollout','stored-items']:
            lines+=['## '+stream+' stream','']
            for origin,ordinal,timestamp,role,item in messages:
                if origin==stream:lines+=['### '+role+' · record '+str(ordinal)+' · '+str(timestamp),'',body_text(item),'']
        (folder/'transcript.md').write_text('\n'.join(lines),encoding='utf-8',newline='\n')
        e['validation_reexport']={'method':'Same captured stored item IDs and same original rollout line numbers/byte cutoff; no later turns selected','checked_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'privacy_redactions_this_pass':dict(s.counts)}
        (folder/'metadata.json').write_text(json.dumps(e,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        print(e['id'],len(old),'stored items validated')
    (K/'chat-history/archive-manifest.json').write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':main()
