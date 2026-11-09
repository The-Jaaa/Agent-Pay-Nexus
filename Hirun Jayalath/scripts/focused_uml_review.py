"""Five targeted model fixes; preserve the previous corrected package verbatim."""
from pathlib import Path
import copy,csv,hashlib,html,json,shutil,subprocess,time,zipfile
import xml.etree.ElementTree as E
from pypdf import PdfReader,PdfWriter
import correct_individual_contributions_final as util

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'output/individual_contributions_final'
OUT=ROOT/'output/individual_contributions_focused_review'
QA=ROOT/'tmp/individual_contributions_focused_review'
FOLDERS=sorted(p.name for p in BASE.iterdir() if p.is_dir() and p.name[:2].isdigit())
TYPES=['01_Use_Case','02_ER','03_Activity','04_Sequence','05_Class']
CHANGES={}

class Doc(util.Edit):
    def save(self):
        E.indent(self.top);self.tree.write(self.path,encoding='utf-8',xml_declaration=True)
        CHANGES[str(self.path.relative_to(OUT)).replace('\\','/')]=self.changes
    def remove(self,*ids):
        for id in ids:
            c=self.cells[id]
            for parent in self.root.iter():
                if c in list(parent):parent.remove(c);break
            del self.cells[id]
    def route(self,id,source=None,target=None,points=None,**style):
        c=self.cells[id]
        if source:c.set('source',source)
        if target:c.set('target',target)
        self.style(id,**style)
        g=c.find('mxGeometry');old=g.find('Array')
        if old is not None:g.remove(old)
        if points:
            a=E.SubElement(g,'Array',**{'as':'points'})
            for x,y in points:E.SubElement(a,'mxPoint',x=str(x),y=str(y))
    def entity_move(self,start,x,y):
        old=self.geom('n'+str(start));dx=x-float(old.get('x'));dy=y-float(old.get('y'))
        for n in range(start,start+4):
            g=self.geom('n'+str(n));g.set('x',str(float(g.get('x'))+dx));g.set('y',str(float(g.get('y'))+dy))
    def relation(self,id,a,b,label,left,right,points=None,**style):
        edge=self.add_edge(id,a,b,label,'endArrow=none;startArrow=none;',points=points)
        self.style(id,**style)
        for suffix,val,pos in [('a',left,-.82),('b',right,.82)]:
            c=E.SubElement(self.root,'mxCell',id=id+'_'+suffix,value=val,vertex='1',connectable='0',parent=id,style='edgeLabel;html=1;align=center;verticalAlign=middle;resizable=0;fontFamily=Arial;fontSize=13;labelBackgroundColor=#ffffff;')
            g=E.SubElement(c,'mxGeometry',x=str(pos),y='0',relative='1',**{'as':'geometry'});E.SubElement(g,'mxPoint',x='0',y='-15',**{'as':'offset'});self.cells[c.get('id')]=c
        return edge

def begin():
    assert not OUT.exists(),'Refusing to overwrite an existing review package.'
    QA.mkdir(parents=True,exist_ok=True)
    hashes={str(p):util.sha(p) for p in BASE.rglob('*') if p.is_file()}
    for p in [Path(r'C:\Users\USER\Desktop\30_AgentOps_Final Proposal.pdf'),Path(r'C:\Users\USER\Desktop\AgentOps_ER_diagram.drawio'),Path(r'C:\Users\USER\Desktop\AgentPay_Nexus_Final_Use_Case_Corrected.drawio')]:hashes[str(p)]=util.sha(p)
    (QA/'before_hashes.json').write_text(json.dumps(hashes,indent=2),encoding='utf-8')
    shutil.copytree(BASE,OUT)

def wallet_er():
    d=Doc(OUT/FOLDERS[2]/'02_ER.drawio')
    # Preserve six existing editable entities, add only the established shared parent.
    for start,x,y in [(5,70,180),(9,710,180),(21,1350,180),(13,70,660),(17,710,660),(25,1350,660)]:d.entity_move(start,x,y)
    d.add_vertex('shared_mandate_box','',710,1140,470,250,'rounded=0;')
    d.add_vertex('shared_mandate_header','MANDATE',710,1140,470,46,'fontStyle=1;fontSize=16;align=center;fillColor=#eef3f8;')
    d.add_vertex('shared_mandate_fields','PK mandate_id<br>mandate_type: CHECKOUT | PAYMENT<br>FK issuer_id -&gt; PARTICIPANT [external]<br>schema_version; issued_at; expires_at<br>checkout_hash; payload_hash',724,1198,442,180,'text;strokeColor=none;fillColor=none;align=left;verticalAlign=middle;spacing=0;')
    d.add_vertex('shared_mandate_port','',710,1140,470,250,'fillColor=none;strokeColor=none;')
    d.set('n15','PK,FK mandate_id -&gt; MANDATE<br>FK,UQ checkout_id -&gt; CHECKOUT<br>FK,UQ approval_id -&gt; APPROVAL_REQUEST [proposed]','Show a real subtype PK/FK to the displayed parent; shared signature/expiry metadata belongs to MANDATE.')
    d.set('n19','PK,FK mandate_id -&gt; MANDATE<br>FK,UQ checkout_mandate_id -&gt; CheckoutMandate<br>FK credential_id -&gt; MOCK_CREDENTIAL<br>FK wallet_id -&gt; WALLET [external]<br>amount; currency; approved_at','Use the shared MANDATE key for the payment subtype and keep only subtype-specific fields.')
    d.set('n27','PK signature_id<br>FK mandate_id -&gt; MANDATE<br>key_ref; algorithm; signature_value<br>signed_at','Resolve the previously dangling conceptual FK to the visible MANDATE entity.')
    d.remove('e41','mult42','mult43','e44','mult45','mult46')
    d.route('e29',exitX=1,exitY=.5,entryX=0,entryY=.5)
    d.route('e32',points=[(827.5,550),(422.5,550)],exitX=.25,exitY=1,entryX=.75,entryY=0)
    d.route('e35',exitX=1,exitY=.5,entryX=0,entryY=.5)
    d.route('e38',points=[(1467.5,510),(1062.5,510)],exitX=.25,exitY=1,entryX=.75,entryY=0)
    d.relation('subtype_checkout','shared_mandate_port','n16','checkout subtype','1','0..1',points=[(620,1265),(620,1020),(305,1020)],exitX=0,exitY=.5,entryX=.5,entryY=1)
    d.relation('subtype_payment','shared_mandate_port','n20','payment subtype','1','0..1',exitX=.5,exitY=0,entryX=.5,entryY=1)
    d.relation('mandate_signature','shared_mandate_port','n28','has signatures','1','1..*',points=[(1300,1265),(1300,1020),(1585,1020)],exitX=1,exitY=.5,entryX=.5,entryY=1)
    d.note('MANDATE specialization is disjoint and total in this Wallet projection: each parent has exactly one CHECKOUT or PAYMENT subtype; subtype PK = FK.\nEach signed MANDATE has 1..* SIGNATURE records; each SIGNATURE belongs to exactly one MANDATE. No direct subtype-to-signature FK is implied.\nApproval must match the same checkout/hash. Physical tables and proposed approval FK direction still require team ratification.','Use the local overall ER parent/signature cardinality and Class abstract-parent model; make conceptual constraints explicit.')
    g=d.geom('n47');g.set('y','1470');g.set('width','1820');g.set('height','90')
    for id in ['n2','n3','n4']:d.geom(id).set('width','1820')
    d.model.set('pageWidth','1900');d.model.set('dx','1900');d.model.set('pageHeight','1610');d.model.set('dy','1610')
    d.changes.append({'cell':'shared_mandate_box','reason':'Display the shared parent already established by the local overall ER and Class models; replace ambiguous signature XOR links with one parent-signature association.'})
    d.save()

def bank_activity():
    d=Doc(OUT/FOLDERS[4]/'03_Activity.drawio')
    # Descending/independent branches are edited by stable IDs; later geometry is shifted only when necessary.
    branches=[('n14','n16','n17','e18','evidence','Emit rejection audit','Return structured evidence rejection to Wallet'),
              ('n23','n25','n26','e27','replay','Emit replay / key-conflict audit','Return prior outcome OR key-conflict rejection'),
              ('n32','n34','n35','e36','decline','Emit decline audit','Return structured decline to Wallet')]
    for action,outer,inner,end_edge,prefix,audit_text,result_text in branches:
        g=d.geom(action);x=float(g.get('x'));y=float(g.get('y'))
        d.gap(y+90,310)
        audit_id=prefix+'_audit';result_id=prefix+'_result'
        d.add_vertex(audit_id,html.escape(audit_text),x,y+110,155,80,'rounded=1;arcSize=16;align=center;fontSize=12;spacing=7;')
        d.add_vertex(result_id,html.escape(result_text),x,y+220,155,80,'rounded=1;arcSize=16;align=center;fontSize=12;spacing=7;')
        for id,yy in [(outer,y+330),(inner,y+336)]:d.geom(id).set('y',str(yy))
        d.add_edge(prefix+'_to_audit',action,audit_id,style='exitX=.5;exitY=1;entryX=.5;entryY=0;')
        d.add_edge(prefix+'_to_result',audit_id,result_id,style='exitX=.5;exitY=1;entryX=.5;entryY=0;')
        d.route(end_edge,source=result_id,exitX=.5,exitY=1,entryX=.5,entryY=0)
        d.changes.append({'cell':prefix+'_audit/result','reason':'Make unsuccessful/repeated-request audit emission and result return explicit before a local final node; keep return routes clear of success control flow.'})
    d.set('n14','Prepare evidence rejection; no debit or ledger','Keep invalid evidence outside authorization and preserve a structured outcome.')
    d.set('n23','Same hash: select prior outcome; different hash: key conflict','A repeated request returns prior outcome (including pending) or rejects key reuse; never executes again.')
    d.set('n32','Persist decline and reason; no debit or ledger','Keep decline persistence separate from its explicit audit/result steps.')
    d.set('n42','Emit success audit; return approved result to Wallet','Show the success result handling explicitly alongside the three unsuccessful/replay branches.')
    d.set('n31','Account / funds / limits valid?','Keep the decision text inside its diamond.')
    d.note('Every shown outcome emits a redacted audit event with trace and any allocated transaction ID, then returns a result to Wallet.\nReplay uses the stored result (including pending/declined/success); changed payload with the same key returns conflict. Neither creates another ledger entry.\nInvalid evidence/declines never debit. Final nodes end this invocation; they do not suppress auditing or result delivery. Merchant still validates success separately.','Replace a note-only guarantee with explicit audited/returned branch paths, without changing authorization or idempotency rules.')
    d.save()

def audit_use_case():
    d=Doc(OUT/FOLDERS[3]/'01_Use_Case.drawio')
    d.set('n6','Source component','One source actor submits events; Audit owns persistence.')
    d.set('n7','Submit audit event','Frame the source actor goal as submission, not direct storage invocation.')
    d.set('n12','Return structured rejection','Represent the invalid submission outcome inside Audit service.')
    d.remove('n11','e14','e15')
    d.add_edge('append_if_valid','n13','n7','<<extend>>\n[event valid]','dashed=1;endArrow=open;endFill=0;exitX=.5;exitY=0;entryX=.75;entryY=1;',points=[(1055,360),(592.5,360)])
    d.add_edge('reject_if_invalid','n12','n7','<<extend>>\n[event invalid]','dashed=1;endArrow=open;endFill=0;exitX=.25;exitY=0;entryX=.25;entryY=1;')
    d.note('Source components submit events only. Audit service always validates the submitted data; append occurs only for a valid event.\nAppend immutable record and Return structured rejection extend submission under mutually exclusive guards. Neither is directly invoked by a source actor.\nSearch is read-only; trace/allocated transaction IDs are preserved; redact secrets. FR-14,15; NFR-03,12,13.','Enforce collection/validation/conditional persistence as Audit responsibilities; leave search and health functions unchanged.')
    d.changes.append({'cell':'e14/e15','reason':'Remove external source-to-storage association and unconditional storage include; append is a conditional Audit-owned extension of submission.'})
    d.save()

def merchant_use_case():
    d=Doc(OUT/FOLDERS[1]/'01_Use_Case.drawio')
    d.remove('n18')
    d.geom('n13').set('y','477.5')
    d.route('e15',target='n13',points=[(750,440),(750,500)],exitX=1,exitY=.5,entryX=0,entryY=.25)
    d.route('e20',target='n13',points=[(790,605),(790,545)],exitX=1,exitY=.5,entryX=0,entryY=.75)
    d.note('One shared Validate current price and stock use case is included by both Manage cart selection and Create checkout.\nInclude arrows point from the invoking use case to that shared function. Order/inventory completion remains a valid-success extension of result handling.\nRepeated actor symbols denote the same actor; no authorization or shopping responsibility is changed. FR-04,05,06,13,16.','Consolidate duplicate validation ovals without changing include/extend semantics or unrelated use cases.')
    d.changes.append({'cell':'n18/e20','reason':'Duplicate Validate current price and stock merged into n13; both existing include relations now target the same function.'})
    d.save()

def wallet_use_case():
    d=Doc(OUT/FOLDERS[2]/'01_Use_Case.drawio')
    d.remove('n16','n17','e19')
    d.route('e20',target='n12',points=[(760,605),(760,520),(592.5,520)],exitX=0,exitY=.5,entryX=.75,entryY=1)
    d.note('One Decide purchase use case displays exact terms (include) and obtains explicit approval/rejection.\nObtain approved CheckoutMandate/create-sign PaymentMandate extends that same decision only [approved & valid]. Merchant signs approved checkout evidence.\nWallet verifies the approved mandate before payment evidence; rejection/expiry/changed terms cannot authorize payment. FR-07,08,09,10,16.','Merge the repeated decision oval while retaining mandatory terms display and conditional approved-mandate processing.')
    d.changes.append({'cell':'n17/e20','reason':'Duplicate Decide purchase merged into n12; remove its redundant Shopper association; extension still points from approved processing to the decision base.'})
    d.save()

def canonical(e):
    e=copy.deepcopy(e)
    for n in e.iter():
        if n.text is not None and not n.text.strip():n.text=None
        if n.tail is not None and not n.tail.strip():n.tail=None
    return E.tostring(e)

def sync():
    affected=set()
    for folder in FOLDERS:
        p=OUT/folder/'00_All_Five_Diagrams.drawio'
        rels=[rel for rel in CHANGES if rel.startswith(folder+'/')]
        if not rels:continue
        t=E.parse(p);root=t.getroot()
        for rel in rels:
            page=copy.deepcopy(E.parse(OUT/rel).getroot().find('diagram'))
            old=next(d for d in root.findall('diagram') if d.get('name')==page.get('name'));index=list(root).index(old);root.remove(old);root.insert(index,page)
        E.indent(root);t.write(p,encoding='utf-8',xml_declaration=True);affected.add(folder)
    return affected

def render_one(p):
    util.export_one(p,p.with_suffix('.pdf'))
    prefix=QA/(p.parent.name+'_'+p.stem)
    subprocess.run([str(util.POPPLER),'-singlefile','-scale-to','2400','-png',str(p.with_suffix('.pdf')),str(prefix)],check=True,capture_output=True)

def build():
    begin();wallet_er();bank_activity();audit_use_case();merchant_use_case();wallet_use_case();affected=sync()
    assert len(CHANGES)==5 and len(affected)==4
    (QA/'changes.json').write_text(json.dumps(CHANGES,indent=2),encoding='utf-8')
    for rel in CHANGES:
        p=OUT/rel;assert util.validate(p)==1;render_one(p);print('Rendered',rel,flush=True)
    for folder in sorted(affected):
        util.export_one(OUT/folder/'00_All_Five_Diagrams.drawio',QA/(folder+'_combined.pdf'),True)
        print('Five-page combined verified',folder,flush=True)

def finish():
    changes=json.loads((QA/'changes.json').read_text());hashes=json.loads((QA/'before_hashes.json').read_text())
    assert all(util.sha(Path(p))==h for p,h in hashes.items()),'An original file changed'
    rows=[];writer=PdfWriter();changed_count=0;allpaths=[]
    for folder in FOLDERS:
        combined=E.parse(OUT/folder/'00_All_Five_Diagrams.drawio').getroot().findall('diagram')
        for stem,page in zip(TYPES,combined):
            p=OUT/folder/(stem+'.drawio');old=BASE/folder/(stem+'.drawio');rel=str(p.relative_to(OUT)).replace('\\','/')
            is_changed=util.sha(p)!=util.sha(old);assert is_changed==(rel in changes);changed_count+=is_changed
            assert util.validate(p)==1 and canonical(page)==canonical(E.parse(p).getroot().find('diagram'))
            pdf=p.with_suffix('.pdf');assert len(PdfReader(pdf).pages)==1
            if not is_changed:assert util.sha(pdf)==util.sha(old.with_suffix('.pdf'))
            writer.append(str(pdf));allpaths.append(p)
            rows.append({'file':rel,'status':'CORRECTED' if is_changed else 'UNCHANGED','before_sha256':util.sha(old),'after_sha256':util.sha(p)})
        if folder in {Path(r).parts[0] for r in changes}:assert len(PdfReader(QA/(folder+'_combined.pdf')).pages)==5
        else:assert util.sha(OUT/folder/'00_All_Five_Diagrams.drawio')==util.sha(BASE/folder/'00_All_Five_Diagrams.drawio')
    assert changed_count==5 and len(allpaths)==25
    # Verify unrelated overall files and all non-derived diagrams are byte-preserved.
    for old in (BASE/'overall_review').iterdir():
        if old.is_file():assert util.sha(old)==util.sha(OUT/'overall_review'/old.name)
    with (OUT/'All_25_Individual_Diagrams.pdf').open('wb') as stream:writer.write(stream)
    assert len(PdfReader(OUT/'All_25_Individual_Diagrams.pdf').pages)==25
    # Outcome reachability: each unsuccessful/replay branch must encounter its audit then result before ending.
    bank=Doc(OUT/FOLDERS[4]/'03_Activity.drawio')
    for prefix,action,end in [('evidence','n14','n16'),('replay','n23','n25'),('decline','n32','n34')]:
        path=[action,prefix+'_audit',prefix+'_result',end]
        edges={(c.get('source'),c.get('target')) for c in bank.root if c.get('edge')=='1'}
        assert all((a,b) in edges for a,b in zip(path,path[1:])),prefix
    wallet=Doc(OUT/FOLDERS[2]/'02_ER.drawio')
    assert wallet.cells['mandate_signature'].get('source')=='shared_mandate_port'
    assert wallet.cells['mandate_signature'].get('target')=='n28'
    assert 'PK,FK mandate_id' in wallet.cells['n15'].get('value') and 'PK,FK mandate_id' in wallet.cells['n19'].get('value')
    audit=Doc(OUT/FOLDERS[3]/'01_Use_Case.drawio')
    assert audit.cells['append_if_valid'].get('source')=='n13' and audit.cells['append_if_valid'].get('target')=='n7'
    assert not any(c.get('source')=='n6' and c.get('target')!='n7' for c in audit.root if c.get('edge')=='1')
    merchant=Doc(OUT/FOLDERS[1]/'01_Use_Case.drawio');assert merchant.cells['e15'].get('target')==merchant.cells['e20'].get('target')=='n13'
    walletuc=Doc(OUT/FOLDERS[2]/'01_Use_Case.drawio');assert walletuc.cells['e20'].get('target')=='n12' and walletuc.cells['e15'].get('source')=='n12'

    report='''# AgentPay - Nexus: focused UML review

**Five individual diagrams corrected; the other 20 are byte-for-byte unchanged from the previous corrected package. Original files and all overall copies are preserved.**

| Confirmed finding | Source verification | Correction |
|---|---|---|
| Wallet ER references an undisplayed MANDATE | Local overall ER has MANDATE 1 to 1..* SIGNATURE and MANDATE 1 to 0..1 of each subtype; local overall Class has abstract Mandate with CheckoutMandate/PaymentMandate specialization. | Added the established shared parent. Both subtype mandate_id fields are PK/FK; each subtype row belongs to exactly one parent. Parent specialization is disjoint/total for this Wallet projection. Each signed parent owns 1..* signatures; each signature has exactly one parent. Removed direct subtype-to-signature associations and moved common fields to MANDATE. |
| Bank unsuccessful/repeated branches end before visible audit/result actions | Proposal Section 5.1, FR-11/12/14/16 and NFR-03/05 require structured results, traceable outcomes and no duplicate execution. Existing overall sequence includes failed/pending-result and audit messages; Bank Class exposes duplicate detection and decline. | Invalid evidence, decline and repeated-key paths each explicitly emit their redacted audit event, return the proper result to Wallet, then terminate. Same hash returns prior outcome (including pending); different hash returns conflict. No unsuccessful/replay path debits or writes a second ledger. Routes to local final nodes remain within the branch column and clear of the success path. |
| Audit source actor directly invokes Store valid audit event | FR-14 says components emit events; FR-15 and local AuditService.collectEvent/append-only storage assign collection and persistence to Audit. | A source component submits an event. Validation is an include. Immutable append extends submission only [event valid]; structured rejection extends it [event invalid]. Removed the source-to-storage association. Search/health functions unchanged. |
| Merchant repeats Validate current price and stock; Wallet repeats Decide purchase | FR-05/06 and overall Use Case contain one price/inventory validator; FR-07 and the overall review/decision use case identify one shopper decision. | Merchant cart/checkout includes share one validator oval. Wallet terms-display include and approved-mandate extension both attach to the same Decide purchase oval. Include points to the reused function; extend points to its base. Distinct review, verification and detail subfunctions were retained. |

## Affected files

- `02_Merchant_and_Cart/01_Use_Case.drawio`
- `03_Secure_Wallet_and_AP2_Mandates/01_Use_Case.drawio`
- `03_Secure_Wallet_and_AP2_Mandates/02_ER.drawio`
- `04_Audit_Transaction_and_Monitoring/01_Use_Case.drawio`
- `05_Mock_Bank_and_Payment/03_Activity.drawio`

Their five PDFs were re-exported through native draw.io and visually checked. Only the four affected five-page combined files changed; their pages match the corresponding individual XML, and each rendered as five pages. The Shopping combined file is unchanged. The 25-page PDF compilation is updated.

## Checks and limits

- All 25 individual files parse; cell IDs/references resolve. Native draw.io exported all five changed files, and every resulting PDF reopened and rendered. Branch-reachability checks confirm audit then result-return before each unsuccessful/repeated local final node. Include/extend targets and duplicate removal were checked directly.
- SHA-256 comparison verifies the original corrected package and inspected primary source files are untouched; all 20 unrelated individual diagrams/PDFs and every overall reference/corrected copy retain their previous bytes. See `FOCUSED_REVIEW_MANIFEST.json` and `FOCUSED_CHANGE_LOG.json`.
- Source proposal: `C:/Users/USER/Desktop/30_AgentOps_Final Proposal.pdf`, Section 5.1 and Appendices B/C. Existing models inspected: `overall_review/Overall_ER_Approval_Reference_Candidate.drawio`, `Overall_Class_Approval_Corrected.drawio`, `Overall_Sequence_Approval_Corrected.drawio`, and `Overall_Use_Case_Reference_Unchanged.drawio` in the prior corrected package.
- This is a conceptual schema correction, not implemented DDL. Disjoint/total specialization is scoped to CHECKOUT/PAYMENT mandates displayed here. Physical subtype tables, approval FK direction and evidence serialization still require team ratification; no additional mandate types are asserted.
- Online Lucidchart canvas contents were not available as verified sources. **Full consistency with current online documents is not claimed.** Older reports retained in the package describe prior correction passes; this report is the current five-file change scope.
'''
    (OUT/'CHANGE_REPORT.md').write_text(report,encoding='utf-8')
    (OUT/'FOCUSED_CHANGE_LOG.json').write_text(json.dumps(changes,indent=2),encoding='utf-8')
    (OUT/'FOCUSED_REVIEW_MANIFEST.json').write_text(json.dumps({'baseline_hashes_preserved':hashes,'files':rows},indent=2),encoding='utf-8')
    (OUT/'README.md').write_text('# AgentPay - Nexus: focused review\n\nFive targeted diagrams corrected; 20 retained unchanged.\n\n[Current concise change report](CHANGE_REPORT.md)\n\nMember folders contain editable individual and synchronized combined draw.io files, with PDFs. The updated 25-page PDF is included. All overall copies are preserved. Earlier reports describe the previous baseline; see CHANGE_REPORT.md for this review. Online Lucidchart equivalence remains unverified.\n',encoding='utf-8')
    archive=OUT.parent/'AgentPay_Nexus_Targeted_Review_Final.zip'
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
        for p in sorted(OUT.rglob('*')):
            if p.is_file():z.write(p,p.relative_to(OUT.parent))
    with zipfile.ZipFile(archive) as z:assert z.testzip() is None
    print('PASS: 5 corrected / 20 unchanged; 4 synchronized combined files; original hashes preserved; ZIP integrity checked.')
    print(archive)

if __name__=='__main__':
    import sys
    if 'finish' in sys.argv:finish()
    else:build()
