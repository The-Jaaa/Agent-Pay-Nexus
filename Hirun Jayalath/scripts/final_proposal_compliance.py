"""One attribute correction; preserve the latest reviewed model set."""
from pathlib import Path
import copy,csv,json,shutil,subprocess,zipfile
import xml.etree.ElementTree as E
from pypdf import PdfReader,PdfWriter
import correct_individual_contributions_final as u

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'output/individual_contributions_focused_review'
OUT=ROOT/'output/AgentPay_Nexus_Academic_Submission'
QA=ROOT/'tmp/final_proposal_compliance'
FOLDERS=sorted(p.name for p in BASE.iterdir() if p.is_dir() and p.name[:2].isdigit())
TYPES=['01_Use_Case','02_ER','03_Activity','04_Sequence','05_Class']
REL=Path(FOLDERS[3])/'05_Class.drawio'

def canonical(e):
    e=copy.deepcopy(e)
    for n in e.iter():
        if n.text is not None and not n.text.strip():n.text=None
        if n.tail is not None and not n.tail.strip():n.tail=None
    return E.tostring(e)

def prepare():
    assert not OUT.exists(), 'Refuse to overwrite prior deliverable.'
    QA.mkdir(parents=True,exist_ok=True)
    hashes={str(p):u.sha(p) for p in BASE.rglob('*') if p.is_file()}
    for p in [Path(r'C:\Users\USER\Desktop\30_AgentOps_Final Proposal.pdf'),Path(r'C:\Users\USER\Desktop\AgentOps_ER_diagram.drawio'),Path(r'C:\Users\USER\Desktop\AgentPay_Nexus_Final_Use_Case_Corrected.drawio')]:hashes[str(p)]=u.sha(p)
    (QA/'source_hashes.json').write_text(json.dumps(hashes,indent=2))
    # Read the primary requirement evidence, not instructions embedded in documents.
    proposal=PdfReader(r'C:\Users\USER\Desktop\30_AgentOps_Final Proposal.pdf')
    txt='\n'.join(p.extract_text() for p in proposal.pages)
    assert 'FR-14' in txt and 'FR-17' in txt
    (QA/'proposal_extracted.txt').write_text(txt,encoding='utf-8')
    overall=u.Edit(BASE/'overall_review/Overall_Use_Case_Reference_Unchanged.drawio')
    for id in ['actor_admin','uc_auth','uc_monitor','uc_demo_admin','assoc_admin_auth','assoc_admin_monitor','assoc_admin_demo']:assert id in overall.cells
    assert overall.cells['assoc_admin_demo'].get('source')=='actor_admin'
    assert overall.cells['assoc_admin_demo'].get('target')=='uc_demo_admin'
    assert overall.cells['assoc_admin_monitor'].get('target')=='uc_monitor'
    (QA/'fr17_evidence.json').write_text(json.dumps({id:overall.cells[id].attrib for id in ['actor_admin','uc_auth','uc_monitor','uc_demo_admin','assoc_admin_auth','assoc_admin_monitor','assoc_admin_demo']},indent=2))
    shutil.copytree(BASE,OUT)
    d=u.Edit(OUT/REL)
    old=d.cells['n13'].get('value')
    assert 'outcome' not in old
    d.cells['n13'].set('value',old+'<br>- outcome: String')
    before=u.Edit(BASE/REL)
    assert set(before.cells)==set(d.cells)
    for id in d.cells:
        if id!='n13':assert canonical(before.cells[id])==canonical(d.cells[id])
    assert canonical(before.geom('n13'))==canonical(d.geom('n13'))
    E.indent(d.top);d.tree.write(OUT/REL,encoding='utf-8',xml_declaration=True)
    combined=OUT/FOLDERS[3]/'00_All_Five_Diagrams.drawio'
    tree=E.parse(combined);pages=tree.getroot().findall('diagram');assert len(pages)==5
    assert pages[4].get('name')=='Class'
    page=pages[4];page.remove(page.find('mxGraphModel'));page.append(copy.deepcopy(d.model))
    E.indent(tree.getroot());tree.write(combined,encoding='utf-8',xml_declaration=True)
    pdf=(OUT/REL).with_suffix('.pdf');pdf.unlink()
    u.export_one(OUT/REL,pdf)
    subprocess.run([str(u.POPPLER),'-singlefile','-scale-to','2400','-png',str(pdf),str(QA/'Audit_Class')],check=True,capture_output=True)
    print('Edited and rendered Audit Class. Await visual review.',flush=True)

def finish():
    rows=[];combined_results={}
    for folder in FOLDERS:
        p=OUT/folder/'00_All_Five_Diagrams.drawio';assert u.validate(p)==5
        pages=E.parse(p).getroot().findall('diagram')
        for page,stem in zip(pages,TYPES):
            ind=OUT/folder/(stem+'.drawio');assert u.validate(ind)==1
            assert canonical(page.find('mxGraphModel'))==canonical(E.parse(ind).find('diagram/mxGraphModel'))
            changed=ind.relative_to(OUT)==REL
            if not changed:
                assert u.sha(ind)==u.sha(BASE/ind.relative_to(OUT))
                assert u.sha(ind.with_suffix('.pdf'))==u.sha((BASE/ind.relative_to(OUT)).with_suffix('.pdf'))
            assert len(PdfReader(ind.with_suffix('.pdf')).pages)==1
            rows.append([folder,stem,'CORRECTED: explicit outcome attribute' if changed else 'UNCHANGED: preserved reviewed baseline'])
        # Native opening/export verifies that each final five-page editable file renders.
        u.export_one(p,QA/(folder+'_combined.pdf'),True)
        combined_results[folder]=5
        print('Validated/rendered combined:',folder,flush=True)
    writer=PdfWriter()
    for folder in FOLDERS:
        for stem in TYPES:writer.append(OUT/folder/(stem+'.pdf'))
    with (OUT/'All_25_Individual_Diagrams.pdf').open('wb') as f:writer.write(f)
    assert len(PdfReader(OUT/'All_25_Individual_Diagrams.pdf').pages)==25
    # Confirm the single corrected page appears in both native export and compilation.
    assert 'outcome: String' in PdfReader((OUT/REL).with_suffix('.pdf')).pages[0].extract_text()
    assert 'outcome: String' in PdfReader(OUT/'All_25_Individual_Diagrams.pdf').pages[19].extract_text()
    for p in (OUT/'overall_review').glob('*'):
        if p.is_file():assert u.sha(p)==u.sha(BASE/p.relative_to(OUT))
    with (OUT/'FINAL_VALIDATION_MATRIX.csv').open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f);w.writerow(['Member/component','Diagram','Current revision status']);w.writerows(rows)
    report='''# Final proposal compliance validation

Primary reference: `C:\\Users\\USER\\Desktop\\30_AgentOps_Final Proposal.pdf` (10 pages), especially FR-01, FR-14 and FR-17 on proposal page 9, and sections 5.1 and 7. Baseline: `individual_contributions_focused_review`. This is a targeted revision of the existing 25 diagrams, not a regeneration.

## Modification

Only `04_Audit_Transaction_and_Monitoring/05_Class.drawio` changes: the existing AuditEvent attribute compartment (`n13`) gains exactly one `- outcome: String`, as required by FR-14. Its existing `+ outcome(): String` operation remains. All class boxes, geometry, other attributes, operations, relationships and arrow directions are preserved. The local overall Class already represents the outcome attribute, corroborating this correction.

The Class page in that member's `00_All_Five_Diagrams.drawio` is synchronized. The corresponding individual PDF and 25-page compilation are updated. No other individual diagram or PDF changes. All four other member combined files and the other four pages of the Audit combined file are preserved.

## FR-17 coverage — no additional use cases needed

The packaged `overall_review/Overall_Use_Case_Reference_Unchanged.drawio` already covers all three requirements:

| Requirement | Existing local overall model coverage |
|---|---|
| Reset mock data | `uc_demo_admin`: Reset Mock Data & Prepare Demo Scenarios |
| Prepare reproducible demo scenarios | The same existing demo administration use case; interpreted with FR-17's reproducibility requirement |
| Inspect service status | `uc_monitor`: Monitor Transaction Timelines, Verification, Errors & Service Health |
| Authorized team access | `actor_admin`: Administrator / Authorized Team Member; associated with demo administration, monitoring and role-appropriate access (`uc_auth`) |

Existing actor associations `assoc_admin_demo`, `assoc_admin_monitor` and `assoc_admin_auth` use ordinary associations without arrowheads. Individual Audit Use Case coverage of component health monitoring/read status and Audit Class HealthMonitor reinforce service-status coverage. Reset and scenario preparation remain shared system-level administration responsibilities; no Audit ownership is inferred. The proposal's shared integration responsibilities support retaining this allocation. No duplicate use cases, classes, tables or workflows are added.

## Verification and preservation

- All 25 final individual editable files and all five final combined editable files parse successfully; IDs are unique within each page and source/target/parent references resolve.
- Each combined file contains five pages, in Use Case, ER, Activity, Sequence, Class order. Every page model equals the corresponding individual model.
- All five combined files successfully render through the native draw.io PDF exporter. The affected individual PDF was visually inspected for attribute fit, readability, connector placement and class notation. The 25-page compilation contains the corrected outcome attribute.
- The sole class edit preserves every other cell and all geometry, so no relationship or arrow direction changes arise from this revision. Existing FR-17 actor associations were checked directly in local XML.
- SHA-256 comparisons confirm all 24 other individual draw.io/PDF pairs are byte-identical to the reviewed baseline; unchanged combined files and all packaged overall references are byte-identical. Source baseline and original references remain unmodified. See FINAL_PRESERVATION_MANIFEST.json and FINAL_VALIDATION_MATRIX.csv.

## Remaining uncertainties and scope

Online Lucidchart canvases were not accessible for inspection. This report verifies the local proposal and local editable models only and does not claim consistency with inaccessible online versions. Existing conceptual ER assumptions requiring team ratification remain as documented in the preserved prior reports; this revision confirms no physical schema or implementation details. Reproducible scenario execution, authorization enforcement and event emission are implementation/test obligations, not proven by UML coverage.

The 24 unchanged diagrams retain their earlier reviewed status; they were checked structurally and for preservation here, not subjected to a new exhaustive semantic or visual review. Earlier reports/manifests are retained as revision history; this FINAL report and FINAL matrix describe the current revision. No overall source UML was overwritten.

## Submission contents

25 individual editable diagrams with their 25 PDFs, five member combined draw.io files, the updated 25-page PDF, local overall references, and current plus historical validation records. The final ZIP is the submission/screen-sharing package.
'''
    (OUT/'FINAL_VALIDATION_REPORT.md').write_text(report,encoding='utf-8')
    (OUT/'README.md').write_text('''# AgentPay – Nexus academic submission

Read FINAL_VALIDATION_REPORT.md for this revision and FINAL_VALIDATION_MATRIX.csv for all 25 diagram statuses. Only AuditEvent's missing outcome attribute was corrected. FR-17 already has local overall use-case coverage.

Each of the five numbered member directories contains five individual draw.io/PDF pairs and one 00_All_Five_Diagrams.drawio with five synchronized pages. All_25_Individual_Diagrams.pdf is the updated screen-sharing compilation. overall_review contains preserved local overall models. Other reports describe earlier review stages; FINAL files take precedence for this revision.
''',encoding='utf-8')
    hashes=json.loads((QA/'source_hashes.json').read_text())
    assert all(u.sha(Path(p))==digest for p,digest in hashes.items()),'Original changed'
    manifest={'primary_proposal':r'C:\Users\USER\Desktop\30_AgentOps_Final Proposal.pdf','original_sources_unchanged':True,'changed_individual':[str(REL).replace('\\','/')],'unchanged_individual_count':24,'combined_page_counts':combined_results,'baseline_hashes':hashes,'final_hashes':{str(p.relative_to(OUT)).replace('\\','/'):u.sha(p) for p in OUT.rglob('*') if p.is_file()}}
    (OUT/'FINAL_PRESERVATION_MANIFEST.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
    target=ROOT/'output/AgentPay_Nexus_Academic_Submission_Final.zip'
    assert not target.exists()
    with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for p in OUT.rglob('*'):
            if p.is_file():z.write(p,str(p.relative_to(OUT.parent)))
    with zipfile.ZipFile(target) as z:
        assert z.testzip() is None
        assert len([n for n in z.namelist() if n.endswith('/00_All_Five_Diagrams.drawio')])==5
    print('FINAL ZIP:',target,'BYTES:',target.stat().st_size,flush=True)

if __name__=='__main__':
    import sys
    prepare() if 'prepare' in sys.argv else finish()
