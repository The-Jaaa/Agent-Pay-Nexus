from pathlib import Path
import copy,csv,hashlib,json,re,zipfile
import xml.etree.ElementTree as E
from pypdf import PdfReader,PdfWriter
from PIL import Image,ImageDraw
import correct_individual_contributions_final as f

TYPES=['01_Use_Case','02_ER','03_Activity','04_Sequence','05_Class']
NAMES=['Use Case','ER','Activity','Sequence','Class']
OWNERS=['Jayalath','Dahamsa','Seneviratne','Udeshika','Kamburawala']

def canonical(e):
    x=copy.deepcopy(e)
    for n in x.iter():
        if n.text is not None and not n.text.strip():n.text=None
        if n.tail is not None and not n.tail.strip():n.tail=None
    return E.tostring(x)

def first_model(p):return E.parse(p).getroot().find('diagram/mxGraphModel')

def run():
    changes=json.loads((f.QA/'change_log.json').read_text())
    originals=json.loads((f.QA/'original_hashes.json').read_text())
    assert all(Path(p).exists() and f.sha(Path(p))==h for p,h in originals.items()),'Original source changed'
    rows=[];changed=[];unchanged=[];writer=PdfWriter()
    for i,folder in enumerate(f.FOLDERS):
        single_pages=[]
        for stem,kind in zip(TYPES,NAMES):
            p=f.OUT/folder/(stem+'.drawio');old=f.OLD/folder/(stem+'.drawio');rel=str(p.relative_to(f.OUT))
            assert f.validate(p)==1
            ischanged=f.sha(p)!=f.sha(old)
            assert ischanged==(rel in changes),(p,'undeclared change')
            (changed if ischanged else unchanged).append(rel)
            pdf=p.with_suffix('.pdf');reader=PdfReader(pdf);assert len(reader.pages)==1
            assert float(reader.pages[0].mediabox.width)>0 and float(reader.pages[0].mediabox.height)>0
            if not ischanged:assert f.sha(pdf)==f.sha(old.with_suffix('.pdf')),'Unchanged diagram PDF changed'
            if ischanged:assert (f.QA/(folder+'_'+stem+'.png')).exists()
            writer.append(str(pdf));single_pages.append(E.parse(p).getroot().find('diagram'))
            reasons='; '.join(dict.fromkeys(c['reason'] for c in changes.get(rel,[]))) if ischanged else 'No targeted defect found; retained byte-for-byte.'
            rows.append({'owner':OWNERS[i],'component':folder,'diagram':kind,'file':rel.replace('\\','/'),'change':'CORRECTED' if ischanged else 'UNCHANGED','artifact_qa':'PASS','design_review':'REVIEW - proposed storage' if kind=='ER' else 'PASS - inspected local sources','summary':reasons,'before_sha256':f.sha(old),'after_sha256':f.sha(p)})
        combined=f.OUT/folder/'00_All_Five_Diagrams.drawio';assert f.validate(combined)==5
        pages=E.parse(combined).getroot().findall('diagram')
        assert len(pages)==len(single_pages)==5
        assert all(canonical(a)==canonical(b) for a,b in zip(pages,single_pages))
        assert len(PdfReader(f.QA/(folder+'_combined.pdf')).pages)==5
    assert len(changed)==17 and len(unchanged)==8,(len(changed),len(unchanged))
    assert len(rows)==25
    # Concrete artifact-level approval invariants (not implementation tests).
    overall=f.Edit(f.OUT/'overall_review/Overall_Sequence_Approval_Corrected.drawio')
    msg_y=lambda id:float(overall.geom(id).find("mxPoint[@as='sourcePoint']").get('y'))
    assert msg_y('m9')<msg_y('m15')<msg_y('fix_merchant_cm')<msg_y('fix_wallet_cm_verify')<msg_y('m16')<msg_y('m18')
    assert 'signedCheckoutMandate' not in E.tostring(overall.model,encoding='unicode')
    oc=f.Edit(f.OUT/'overall_review/Overall_Class_Approval_Corrected.drawio')
    assert oc.cells['m_checkout_evidence_1b'].get('value')=='0..1'
    assert oc.cells['m_checkout_evidence_1a'].get('value')=='1'
    er=f.Edit(f.OUT/f.FOLDERS[2]/'02_ER.drawio')
    assert er.cells['mult42'].get('value')==er.cells['mult45'].get('value')=='0..1'
    sa=f.Edit(f.OUT/f.FOLDERS[0]/'01_Use_Case.drawio')
    assert 'handoff' in sa.cells['n24'].get('value') and 'Forward checkout' in sa.cells['n25'].get('value')
    ma=f.Edit(f.OUT/f.FOLDERS[1]/'03_Activity.drawio')
    assert ma.cells['fix_terms_valid_good'].get('target')=='fix_approved_checkout'
    assert ma.cells['fix_returned_cm_valid_good'].get('target')=='n31'
    wa=f.Edit(f.OUT/f.FOLDERS[2]/'03_Activity.drawio')
    assert wa.cells['fix_verify_approved_good'].get('target')=='n35'
    for p in (f.OUT/'overall_review').glob('*.drawio'):assert f.validate(p)==1

    with (f.OUT/'All_25_Individual_Diagrams.pdf').open('wb') as stream:writer.write(stream)
    assert len(PdfReader(f.OUT/'All_25_Individual_Diagrams.pdf').pages)==25
    (f.OUT/'CHANGE_LOG.json').write_text(json.dumps(changes,indent=2),encoding='utf-8')
    (f.OUT/'PRESERVATION_MANIFEST.json').write_text(json.dumps({'originals_verified_unchanged':originals,'individual_files':rows},indent=2),encoding='utf-8')
    with (f.OUT/'VALIDATION_MATRIX.csv').open('w',newline='',encoding='utf-8-sig') as stream:
        w=csv.DictWriter(stream,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

    report=['# AgentPay - Nexus: targeted final corrections and validation','',
      '**Result: 17 individual diagrams corrected; 8 retained byte-for-byte. All original 25 diagrams, original PDFs, prior combined files and source models remain unchanged.**',
      '', '**Scope of sign-off:** artifact checks and consistency with the inspected local sources passed. This is not full final-system validation or confirmation of the current Lucidchart versions. All five ER designs retain explicitly proposed storage decisions requiring team ratification.',
      '', '## Sources actually inspected','',
      '| Source | Available evidence / status |','|---|---|',
      '| Final proposal | `C:/Users/USER/Desktop/30_AgentOps_Final Proposal.pdf`; Section 5.1, Section 7, FR-05..16 and NFR-02,03,05,06,12,13 reread. |',
      '| Final Overall Use Case | `C:/Users/USER/Desktop/AgentPay_Nexus_Final_Use_Case_Corrected.drawio`; inspected exact nodes/links. `ext_process_review` gates Process Approved Purchase on approval; `inc_process_checkout_mandate` includes creation/signing only within it. Preserved and included unchanged as reference. |',
      '| Local Overall Sequence | `output/diagrams/AgentOps_UML_Sequence_Diagram_Submission.drawio`; compressed XML decoded and inspected. The older Editable variant was also compared. Submission is the source of the corrected copy. |',
      '| Local Overall Class | `output/diagrams/AgentOps_UML_Class_Diagram_Routed.drawio`; exact classes, multiplicities and associations inspected, and compared with the original un-routed variant. Routed is the source of the corrected copy. |',
      '| Existing overall ER | `C:/Users/USER/Desktop/AgentOps_ER_diagram.drawio`; exact entity attributes and relationship endpoints inspected. A narrow approval-reference candidate copy is supplied. |',
      '| Individual diagrams | All 25 native XML models inspected; emphasis on all five Merchant and all five Wallet diagrams. Existing rendered PDFs and current corrected exports reviewed. |',
      '| Current Lucidchart versions | **Not verified.** Prior attempts could not load the canvases. This correction pass does not establish that the local Sequence/Class files are identical to the latest online final documents. No online originals were overwritten. |',
      '', '## Approval contract and contradictions resolved','',
      '1. Merchant validates price/stock and supplies **merchant-signed checkout evidence**. This is not an approved CheckoutMandate and does not authorize payment.',
      '2. Shopping Agent forwards that evidence to Wallet. Wallet verifies it, displays the exact item, merchant, amount, expiry and constraints, and obtains an explicit shopper decision.',
      '3. On explicit approval, Merchant revalidates the same terms. Only unchanged, valid terms permit creation/signing of an **approved CheckoutMandate**. Rejection, expiry or changed terms produces no approved mandate; changed terms require renewed review.',
      '4. Wallet verifies the returned approved CheckoutMandate before creating/signing PaymentMandate, bound to the same approved checkout and selected mock credential.',
      '5. Bank independently verifies payment evidence and applies deterministic account/balance/limit/idempotency controls. Merchant completes order/inventory only after a valid bound successful result, once.',
      '', '| Actual finding | Targeted correction |','|---|---|',
      '| Overall Sequence `m9`..`m12` signed/sent CheckoutMandate before `m15` approval. | Pre-approval messages now identify merchant checkout evidence. Explicit approval, Merchant revalidation/signing, Wallet verification and no-payment alternatives are added to a copy of the original sequence. |',
      '| Overall Class required one CheckoutMandate for every checkout. | Approved evidence is `0..1` at the CheckoutMandate end; every approved mandate still has one checkout. Optional transaction execution is also represented. A creation-contract note defines the temporal gate. |',
      '| Shopping Use Case placed trusted review/decision inside Shopping Agent scope. | Replaced by request/forward Wallet handoff. Wallet remains an external actor; consent UI belongs to Wallet. |',
      '| Merchant Activity/Sequence hid changed-term and returned-mandate failure behavior. | Merchant Activity now has explicit guards before signing and before Wallet payment generation. Merchant Sequence has Wallet verification plus a no-payment alternative; bindApprovedCheckout contract revalidates exact terms. |',
      '| Wallet Activity/Sequence did not explicitly verify the newly returned approved CheckoutMandate before payment creation. | Added verification and a guarded failure exit before PaymentMandate creation; made Merchant conditional-signing ownership explicit. |',
      '| Wallet ER gave SIGNATURE two mandatory subtype parents. | Parent end is `0..1` for each subtype plus an explicit XOR/exactly-one-shared-MANDATE constraint. Redundant signature_ref summaries removed. |',
      '| Overall ER APPROVAL_REQUEST referenced a mandate which should not exist before approval. | Candidate copy changes the FK to checkout_id and reconnects the relation to CHECKOUT. Team must ratify physical FK/storage details; this is not an implemented schema migration. |',
      '| Generic Activity notes called replay/denial/audit outcomes checkout failures and demanded renewed approval. | Replaced all five notes with component-specific outcomes. Replay returns prior outcome; unauthorized audit search is denied; collection has no checkout-review step. |',
      '| Merchant ER omitted required checkout status and left optional cart FK non-null/unspecified. | Restored status and existing external merchant/session FK references; cart_id is explicitly nullable. |',
      '| View/cardinality and UML notation issues. | Audit projections no longer imply new persistent many-to-many links; Bank key claim belongs to base storage, not a read-only view. Fixed UML interface/abstract-class notation and tight decision/frame labels. |',
      '', '## Individual diagram matrix','',
      'Artifact QA PASS = XML IDs/references valid; PDF opens; current rendering visually checked. UNCHANGED also means original `.drawio` and PDF hashes match. ER REVIEW is a schema ratification requirement, not a rendering failure.',
      '', '| Member | Diagram | Change | Artifact QA | Design status |','|---|---|---|---|---|']
    for row in rows:
        report.append(f"| {row['owner']} | [{row['diagram']}]({row['file']}) | {row['change']} | PASS | {row['design_review']} |")
    report+=['','## ER review for all five components','',
      '| Component | Checked relationships / attributes | Decisions still requiring team approval |','|---|---|---|',
      '| Shopping | USER 1 to 0..* sessions; session 1 to 0..* request/progress/checkout records; request 1 to 0..* constraints. Keys and external checkout reference are coherent. | Optional REQUEST_RECORD, INTENT_CONSTRAINT and PROGRESS_UPDATE decomposition versus JSON/session storage; snapshot versus normalized constraint ownership and retention. No confirmed implementation is claimed. |',
      '| Merchant | Product has one inventory record in this baseline; a cart has 0..1 selected product; checkout has 0..1 cart, one product/session/merchant snapshot; checkout and transaction each determine at most one order. Cart FK nullability and status corrected. | One-product cart baseline, persisted CART versus transient selection, direct checkout without cart, unique order constraints. Compact diagrams list some external FKs without drawing every FK line; they are focused projections, not complete DDL. |',
      '| Wallet | One checkout may have many approval attempts; each approved CheckoutMandate has one matching approved decision; each checkout/decision has at most one approved mandate; payment references one approved checkout mandate and mock credential. Signature parents are XOR. | Proposed approval_id / checkout_id FK direction, one approved mandate per immutable checkout, shared MANDATE subtype implementation, signing-key references and exact evidence serialization. Changed terms require a new immutable checkout snapshot and fresh approval. |',
      '| Audit | Trace required; transaction/session refs nullable before allocation. Event is immutable. Details/timeline derive from AUDIT_EVENT; health is operational. | Whether views persist at all, exact timeline/query keys, identity FK strategy, retention/indexes. No new many-to-many table is inferred from the derived grouping. |',
      '| Bank | One account funds many transactions; each transaction has at most one debit entry and success receipt; one key/result projection. Account/amount/currency/receipt must agree with the transaction; duplicate execution forbidden. | Single simulated debit ledger versus a future double-entry model; request_hash format, unique-key claim/concurrency transaction boundary and pending result representation. A read-only view does not acquire the key. |',
      '', '## Overall copies and remaining review','',
      '- `overall_review/Overall_Use_Case_Reference_Unchanged.drawio`: exact unchanged reference; approval gate already correct.',
      '- `overall_review/Overall_Sequence_Approval_Corrected.drawio` and PDF: corrected local Submission copy, with original pre-consent messages and payment result flow retained except the documented approval correction.',
      '- `overall_review/Overall_Class_Approval_Corrected.drawio` and PDF: corrected Routed copy; original class set retained. The pre-existing Product.reserve operation is not used by these individual flows and its unspecified reservation lifecycle remains a team review item, outside this targeted correction.',
      '- `overall_review/Overall_ER_Approval_Reference_Candidate.drawio` and PDF: narrow FK/relationship correction. The rest of the inherited large overall ER layout and physical schema were not redesigned; existing dense routing is not certified overlap-free. Treat this as an approval-reference candidate, not a fully redesigned final overall ER.',
      '- **Still REVIEW:** match local Sequence/Class copies to the latest final Lucidchart versions; ratify the five ER design choices above; pin evidence schemas, approval hash canonicalization, protocol versions, signing serialization/key distribution and logical message transport. These artifacts do not prove a running implementation.',
      '', '## Visual/export and preservation checks','',
      '- All 25 individual XML documents, all five combined documents, three corrected/candidate overall documents and unchanged overall Use Case reference parse and have resolvable IDs/references.',
      '- Seventeen corrected individual PDFs and three overall PDFs were re-exported through native draw.io. Each exists, opens as one page and was rendered with Poppler. Eight unchanged individual PDFs retain the original bytes and prior rendered evidence.',
      '- Each combined document is exactly five labeled pages. Canonical XML equality verifies each page matches its corresponding final individual file; native draw.io also rendered each combined file as five pages.',
      '- Current changed pages and all 25 layouts were visually reviewed. The fixes preserve native editable UML actors, boundaries, guards, lifelines, activations, fragments, class compartments and relationship labels. PDF exports use native diagram size/crop; long sequences need zoom or large-format print and are not claimed readable when shrunk to A4 fit-to-page.',
      '- SHA-256 verification confirms the original package files, all original 25 diagrams/PDFs, original combined documents and inspected local primary sources remain unchanged. The original output folder was copied before targeted cell edits; the full 25-diagram generator was never run.',
      '', '## Package contents','',
      'Five member folders contain the final 25 individual `.drawio` files, 25 individual PDFs and five synchronized combined `.drawio` files. `All_25_Individual_Diagrams.pdf` is the updated 25-page compilation. `CHANGE_LOG.json` records cell-level before/after reasons; `VALIDATION_MATRIX.csv` contains per-diagram status and hashes; `PRESERVATION_MANIFEST.json` records original and final hashes. Original files remain at `output/individual_contributions/`.']
    (f.OUT/'VALIDATION_REPORT.md').write_text('\n'.join(report),encoding='utf-8')
    readme=['# AgentPay - Nexus: targeted final package','',
      '**17 diagrams corrected; 8 unchanged. Originals preserved.**','',
      '[Validation report, source limitations and team review items](VALIDATION_REPORT.md)','',
      '[Per-diagram matrix](VALIDATION_MATRIX.csv)','',
      'Start with a member combined file, or open the updated 25-page PDF. All five diagram pages remain editable in draw.io. Long sequence PDFs retain native size; use zoom or large-format print.','']
    for folder,owner in zip(f.FOLDERS,OWNERS):readme.append(f'- {owner}: [five editable pages]({folder}/00_All_Five_Diagrams.drawio)')
    readme+=['','Corrected/candidate overall copies are in `overall_review/`; originals have not been overwritten. Physical ER choices and latest online overall version equivalence remain subject to team review.']
    (f.OUT/'README.md').write_text('\n'.join(readme),encoding='utf-8')
    # Refresh final visual review sheets without rerendering unchanged or already-approved PDFs.
    for folder in f.FOLDERS:
        sheet=Image.new('RGB',(3000,2100),'#dce3eb');draw=ImageDraw.Draw(sheet)
        for j,stem in enumerate(TYPES):
            p=f.QA/(folder+'_'+stem+'.png')
            if not p.exists():p=f.ROOT/'tmp/individual_contributions'/(folder+'_'+stem+'.png')
            im=Image.open(p).convert('RGB');im.thumbnail((970,970));sheet.paste(im,(j%3*1000+(1000-im.width)//2,j//3*1050+45));draw.text((j%3*1000+20,j//3*1050+12),stem,fill='black')
        sheet.save(f.QA/(folder+'_review.png'))
    archive=f.OUT.parent/'AgentPay_Nexus_Final_UML_Corrected.zip'
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
        for p in sorted(f.OUT.rglob('*')):
            if p.is_file():z.write(p,p.relative_to(f.OUT.parent))
    with zipfile.ZipFile(archive) as z:assert z.testzip() is None
    print('PASS: 17 corrected / 8 unchanged individual models; 5 synchronized combined files; 3 corrected/candidate overall copies.')
    print('Original hashes preserved; changed PDFs + five combined exports verified; ZIP integrity PASS.')
    print(archive)

if __name__=='__main__':run()
