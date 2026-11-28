"""Targeted Bank/Merchant use-case correction, preserving the final reviewed set."""
from pathlib import Path
import copy,csv,json,shutil,subprocess,zipfile
import xml.etree.ElementTree as E
from pypdf import PdfReader,PdfWriter
import correct_individual_contributions_final as u
from final_proposal_compliance import canonical

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'output/AgentPay_Nexus_Academic_Submission'
OUT=ROOT/'output/AgentPay_Nexus_Final_UML_Corrected'
QA=ROOT/'tmp/final_idempotency_use_case'
FOLDERS=sorted(p.name for p in BASE.iterdir() if p.is_dir() and p.name[:2].isdigit())
TYPES=['01_Use_Case','02_ER','03_Activity','04_Sequence','05_Class']
CHANGED=[Path(FOLDERS[4])/'01_Use_Case.drawio',Path(FOLDERS[1])/'01_Use_Case.drawio']

class Doc(u.Edit):
    def remove(self,*ids):
        for id in ids:self.root.remove(self.cells.pop(id))
    def move(self,id,x,y,w=None,h=None):
        g=self.geom(id);g.set('x',str(x));g.set('y',str(y))
        if w is not None:g.set('width',str(w))
        if h is not None:g.set('height',str(h))
    def route(self,id,source,target,points=None,**style):
        c=self.cells[id];c.set('source',source);c.set('target',target)
        self.style(id,**style)
        g=self.geom(id)
        for a in list(g):g.remove(a)
        if points:
            arr=E.SubElement(g,'Array',**{'as':'points'})
            for x,y in points:E.SubElement(arr,'mxPoint',x=str(x),y=str(y))
    def save(self):
        E.indent(self.top);self.tree.write(self.path,encoding='utf-8',xml_declaration=True)

def prepare():
    assert not OUT.exists(),'Do not overwrite existing files.'
    QA.mkdir(parents=True,exist_ok=True)
    originals={str(p):u.sha(p) for p in BASE.rglob('*') if p.is_file()}
    proposal=Path(r'C:\Users\USER\Desktop\30_AgentOps_Final Proposal.pdf')
    originals[str(proposal)]=u.sha(proposal)
    (QA/'originals.json').write_text(json.dumps(originals,indent=2))
    r=PdfReader(proposal)
    for i in [8,9]:(QA/f'proposal_page_{i+1}.txt').write_text(r.pages[i].extract_text(),encoding='utf-8')
    shutil.copytree(BASE,OUT)
    d=Doc(OUT/CHANGED[0])
    d.set('n17','Validate idempotency<br>key and request','Mandatory classification after valid evidence.')
    d.set('n12','Authorize or decline<br>verified new request','Only the new-key extension performs account authorization.')
    d.set('n18','Return previously recorded result<br>without payment re-execution','Only matching key/request replay returns the prior outcome.')
    d.remove('n11','n16','n21','e14','e19')
    d.move('n5',290,160,1550,1110)
    d.move('n17',345,725)
    d.move('n12',880,560)
    d.move('n13',1400,560)
    d.move('n18',880,725)
    d.move('n22',345,1100)
    d.move('n23',880,1100)
    d.move('n26',1950,1100)
    d.move('n28',40,1300,2100,125)
    d.route('e15','n12','n13',exitX=1,exitY=.5,entryX=0,entryY=.5)
    d.route('e20','n18','n17',exitX=0,exitY=.5,entryX=1,entryY=.5)
    d.set('e20','&lt;&lt;extend&gt;&gt;<br>[same key; matching request]','Reverse incorrect include: a replay is conditional, not universal.')
    d.add_edge('include_idempotency','n7','n17','', 'dashed=1;endArrow=open;endFill=0;exitX=0.5;exitY=1;entryX=0.5;entryY=0;')
    d.cells['include_idempotency'].set('value','&lt;&lt;include&gt;&gt;')
    d.add_edge('extend_new_key','n12','n17','', 'dashed=1;endArrow=open;endFill=0;exitX=0;exitY=0.5;entryX=1;entryY=0.2;',points=[(780,605),(780,743)])
    d.cells['extend_new_key'].set('value','&lt;&lt;extend&gt;&gt;<br>[new key]')
    d.add_vertex('reject_key_conflict','Reject conflicting<br>idempotency-key reuse',880,890,350,90,'ellipse;align=center;')
    d.add_edge('extend_conflict','reject_key_conflict','n17','', 'dashed=1;endArrow=open;endFill=0;exitX=0;exitY=0.5;entryX=1;entryY=0.8;',points=[(800,935),(800,797)])
    d.cells['extend_conflict'].set('value','&lt;&lt;extend&gt;&gt;<br>[same key; conflicting request]')
    d.route('e24','n6','n22',points=[(250,301),(250,1145)],exitX=1,exitY=.8,entryX=0,entryY=.5)
    d.route('e25','n23','n22',exitX=0,exitY=.5,entryX=1,entryY=.5)
    d.route('e27','n23','n26',exitX=1,exitY=.5,entryX=0,entryY=.5)
    d.set('n28','Evidence validation is mandatory; invalid evidence terminates with a structured rejection. After valid evidence, idempotency validation is mandatory (atomic key claim + request comparison).<br>Extension point: key classification. Exactly one guard holds: new key; same key/matching request; same key/conflicting request. Extensions point to this base use case.<br>Only a new key continues account/balance/limit checks. Replay returns the stored pending/declined/success outcome; conflict returns rejection. Neither re-executes payment or creates a ledger entry.<br>Authorized execution records decision/debit/ledger/receipt once; Merchant independently validates success and completes each order once. All outcomes emit audit events. One Wallet actor represents all Wallet interactions.<br>FR-10,11,12,14,16; NFR-02,03,05,06,12. Use cases specify responsibilities, not execution order; see the unchanged Activity and Sequence diagrams.','State mandatory gates, exclusive guards and existing no-duplicate invariants without adding workflow.')
    for id in ['n2','n3','n4']:d.geom(id).set('width','2100')
    d.model.set('pageWidth','2200');d.model.set('pageHeight','1470');d.model.set('dx','2200');d.model.set('dy','1470')
    d.save()

    d=Doc(OUT/CHANGED[1])
    d.set('n21','Wallet','Separate Wallet relay from independent Bank result provider.')
    d.add_vertex('merchant_bank_actor','Mock Bank',1370,560,150,95,'shape=umlActor;verticalLabelPosition=bottom;verticalAlign=top;align=center;')
    d.add_edge('bank_result_association','merchant_bank_actor','n22','', 'startArrow=none;endArrow=none;exitX=0;exitY=0.5;entryX=0.5;entryY=0;',points=[(1330,607.5),(1330,690),(510,690)])
    d.set('n26','One shared price/stock validation use case is included by cart selection and checkout creation. Include arrows point to the shared function; valid-success extension points to result handling.<br>Mock Bank provides the bound payment result; Wallet can relay that result (Bank Activity). These are independent systems, shown as separate actors, not a combined role.<br>Repeated Shopping Agent drawings represent the same actor. Merchant validates binding/status and completes each order once; replay returns the existing order with no second stock update. FR-04,05,06,13,16; NFR-05.','Clarify independent participants and preserve existing idempotent Merchant completion.')
    d.geom('n26').set('height','110')
    d.model.set('pageHeight','1080');d.model.set('dy','1080')
    d.save()

    for rel in CHANGED:
        p=OUT/rel;combined=p.parent/'00_All_Five_Diagrams.drawio'
        t=E.parse(combined);pages=t.getroot().findall('diagram');assert len(pages)==5
        page=pages[0];assert page.get('name')=='Use Case'
        page.remove(page.find('mxGraphModel'));page.append(copy.deepcopy(E.parse(p).find('diagram/mxGraphModel')))
        E.indent(t.getroot());t.write(combined,encoding='utf-8',xml_declaration=True)
        pdf=p.with_suffix('.pdf');pdf.unlink();u.export_one(p,pdf)
        prefix=QA/p.parent.name
        subprocess.run([str(u.POPPLER),'-singlefile','-scale-to','2400','-png',str(pdf),str(prefix)],check=True,capture_output=True)
        print('Edited and rendered:',rel,flush=True)

def finish():
    rows=[]
    for folder in FOLDERS:
        combined=OUT/folder/'00_All_Five_Diagrams.drawio'
        assert u.validate(combined)==5
        pages=E.parse(combined).getroot().findall('diagram')
        for page,stem in zip(pages,TYPES):
            p=OUT/folder/(stem+'.drawio');assert u.validate(p)==1
            assert canonical(page.find('mxGraphModel'))==canonical(E.parse(p).find('diagram/mxGraphModel'))
            rel=p.relative_to(OUT)
            assert len(PdfReader(p.with_suffix('.pdf')).pages)==1
            if rel not in CHANGED:
                assert u.sha(p)==u.sha(BASE/rel)
                assert u.sha(p.with_suffix('.pdf'))==u.sha((BASE/rel).with_suffix('.pdf'))
            rows.append([str(rel).replace('\\','/'),'CORRECTED AND VISUALLY REVIEWED' if rel in CHANGED else 'UNCHANGED; structural/preservation checks only'])
        if folder in [FOLDERS[1],FOLDERS[4]]:
            u.export_one(combined,QA/(folder+'_combined.pdf'),True)
            before=E.parse(BASE/folder/'00_All_Five_Diagrams.drawio').getroot().findall('diagram')
            for i in range(1,5):assert canonical(pages[i])==canonical(before[i])
        else:assert u.sha(combined)==u.sha(BASE/folder/'00_All_Five_Diagrams.drawio')
    d=Doc(OUT/CHANGED[0])
    assert d.cells['e20'].get('source')=='n18' and d.cells['e20'].get('target')=='n17'
    assert 'extend' in d.cells['e20'].get('value')
    assert d.cells['include_idempotency'].get('source')=='n7' and d.cells['include_idempotency'].get('target')=='n17'
    assert d.cells['extend_new_key'].get('target')==d.cells['extend_conflict'].get('target')=='n17'
    assert len([c for c in d.cells.values() if 'shape=umlActor' in c.get('style','') and c.get('value')=='Wallet'])==1
    for id in ['e10','include_idempotency','e15','e20','extend_new_key','extend_conflict','e25']:
        styles=dict(s.split('=',1) for s in d.cells[id].get('style').split(';') if '=' in s)
        assert styles.get('dashed')=='1' and styles.get('endArrow')=='open'
    writer=PdfWriter()
    for folder in FOLDERS:
        for stem in TYPES:writer.append(OUT/folder/(stem+'.pdf'))
    with (OUT/'All_25_Individual_Diagrams.pdf').open('wb') as f:writer.write(f)
    assert len(PdfReader(OUT/'All_25_Individual_Diagrams.pdf').pages)==25
    for p in (OUT/'overall_review').rglob('*'):
        if p.is_file():assert u.sha(p)==u.sha(BASE/p.relative_to(OUT))
    with (OUT/'IDEMPOTENCY_VALIDATION_MATRIX.csv').open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f);w.writerow(['Individual diagram','This revision']);w.writerows(rows)
    report='''# Final individual UML correction - change report

## Scope and sources

Baseline: AgentPay_Nexus_Academic_Submission (the latest previous final ZIP contents). Primary proposal: C:\\Users\\USER\\Desktop\\30_AgentOps_Final Proposal.pdf, PDF pages 9-10, FR-11, FR-12, FR-16 and NFR-05. Relevant existing Bank Activity, Sequence and Class diagrams and Merchant Activity/Sequence were inspected. Exactly two individual Use Case diagrams change; all 25 individual diagrams remain editable. No classes, entities or runtime workflows are added.

## Mock Bank and Payment Use Case

- Replaced `Handle repeated request <<include>> Return prior result without execution`. The base is now `Validate idempotency key and request`, included by `Process mock payment request` as the mandatory gate after evidence succeeds. Invalid evidence exits with rejection before that gate, consistent with the existing Activity and Sequence. Includes point from the invoking use case to included behavior.
- Added three mutually exclusive guarded extensions to the validation use case, at its documented key-classification extension point: `[new key]` authorizes or declines the verified new request; `[same key; matching request]` returns the previously recorded result without execution; `[same key; conflicting request]` rejects conflicting reuse. Each dashed open arrow points from the conditional behavior toward the base validation use case. No unconditional include requires a replay result on a conflict or new request.
- Retained evidence verification, account/balance/limit checks, payment decision and authorized-success receipt use cases. Existing ledger responsibilities remain in the unchanged Activity/Sequence/Class: atomic debit plus one ledger entry, stored decision/receipt, IdempotencyGuard claimOrGet/rejectConflictingReuse and LedgerEntry.recordOnce. No new ledger use case or structure was invented.
- Consolidated four repeated Wallet actor drawings into one with ordinary associations to payment processing and decision return. Internal account and idempotency responsibilities remain included/extended behaviors; they are not new Wallet entry points.
- Clarified guards and effects in the existing note: matching replay returns the stored pending/declined/success result, conflicts reject, neither re-executes or adds a ledger entry, and all outcomes are audited. Merchant completion remains separately validated and once only. The layout was expanded only in this diagram to keep these relationships legible.

## Merchant and Cart Use Case

- Split the ambiguous `Mock Bank / Wallet` actor into Wallet and Mock Bank, independently associated with `Handle payment result`. Bank produces the bound result (Merchant Sequence); Wallet can relay it to Merchant (Bank Activity). These are alternative supported interactions, not simultaneous delivery requirements or a new callback protocol.
- Preserved all existing use cases and include/extend directions. Existing repeated Shopping Agent drawings remain explicitly identified as the same actor to avoid unnecessary connector changes. The note reinforces valid-success validation and one-time order/inventory completion.

## Consistency checks

FR-11 is reflected by account/balance/limit checks and duplicate-key classification before authorization. FR-12 retains decision, ledger and receipt/rejection responsibilities. FR-16 is reflected by evidence/conflict rejection and prevention of repeated execution. NFR-05 is reflected by returning stored results without a second ledger entry and Merchant's existing complete-once guards.

The Bank Activity already has atomic claim/hash comparison, separate existing/new-key branches, prior outcome OR key conflict, result return and audit handling. Bank Sequence already has separate same-key/same-payload and same-key/different-payload operands, atomic persistence and Merchant complete-once validation. Bank Class already has IdempotencyGuard and LedgerEntry.recordOnce. Merchant Activity and Sequence preserve existing-order return without a second inventory change. These files were inspected and preserved byte-for-byte. This is model alignment, not a runtime/concurrency test or implementation guarantee.

## Validation and preservation

Both modified diagrams were exported natively and visually inspected for legible labels, connectors and actor/use-case notation. Their dependency arrows were checked for dashed lines, open arrowheads and correct source/target direction; actor associations have no arrowheads. No overlapping ovals or text overflow remain in the modified diagrams.

All 25 individual and five combined editable files passed XML checks for unique IDs and resolved source/target/parent references. Every combined file has exactly five pages in Use Case, ER, Activity, Sequence, Class order, with page models equal to their individual counterparts. The affected two combined files were opened through native PDF export (five pages each); the other three remain byte-identical. The two affected individual PDFs and the 25-page compilation were regenerated. The other 23 draw.io/PDF pairs and every other combined page are unchanged. The original baseline and primary proposal hashes remain unchanged; see IDEMPOTENCY_PRESERVATION_MANIFEST.json. ZIP integrity and five-combined-file count were checked.

## Limits and submission use

No inaccessible Lucidchart canvas was verified. The remaining 23 individual diagrams were preserved and checked structurally, not independently re-reviewed in full for semantic or visual correctness. Earlier conceptual schema/team-approval uncertainties remain unchanged. Earlier reports/manifests describe prior revisions; this report and IDEMPOTENCY_VALIDATION_MATRIX.csv govern this revision.

For live screen sharing, open any numbered member folder's 00_All_Five_Diagrams.drawio. Five editable member files and all 25 individual editable files are included alongside their PDFs and the updated compilation. Original files remain in the previous package, untouched.
'''
    (OUT/'IDEMPOTENCY_CHANGE_REPORT.md').write_text(report,encoding='utf-8')
    (OUT/'README.md').write_text('''# AgentPay - Nexus final editable UML submission

Current revision: read IDEMPOTENCY_CHANGE_REPORT.md and IDEMPOTENCY_VALIDATION_MATRIX.csv. Two individual use-case diagrams change: Bank idempotency semantics and Merchant independent result actors. All other individual diagrams are preserved, including AuditEvent.outcome from the prior correction.

For live sharing, each numbered member folder has 00_All_Five_Diagrams.drawio with five editable pages, plus five individual draw.io/PDF pairs. All_25_Individual_Diagrams.pdf is the current compilation. overall_review contains unchanged local references. Other reports and manifests are historical and retain their original scopes.
''',encoding='utf-8')
    originals=json.loads((QA/'originals.json').read_text())
    assert all(u.sha(Path(p))==h for p,h in originals.items())
    manifest={'baseline':str(BASE),'originals_unchanged':True,'changed_individuals':[str(p).replace('\\','/') for p in CHANGED],'unchanged_individual_count':23,'source_hashes':originals,'final_hashes':{str(p.relative_to(OUT)).replace('\\','/'):u.sha(p) for p in OUT.rglob('*') if p.is_file() and p.name!='IDEMPOTENCY_PRESERVATION_MANIFEST.json'}}
    (OUT/'IDEMPOTENCY_PRESERVATION_MANIFEST.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
    target=ROOT/'output/AgentPay_Nexus_Final_Idempotency_Corrected.zip';assert not target.exists()
    with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for p in OUT.rglob('*'):
            if p.is_file():z.write(p,str(p.relative_to(OUT.parent)))
    with zipfile.ZipFile(target) as z:
        assert z.testzip() is None
        assert len([n for n in z.namelist() if n.endswith('/00_All_Five_Diagrams.drawio')])==5
    print('FINAL ZIP:',target,'bytes',target.stat().st_size,flush=True)

if __name__=='__main__':
    import sys
    prepare() if 'prepare' in sys.argv else finish()
