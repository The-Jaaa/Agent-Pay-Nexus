"""Five evidence-based paragraph edits; all other OOXML parts remain unchanged."""
from pathlib import Path
from zipfile import ZipFile
import hashlib,json,shutil,re
from lxml import etree as E
from docx import Document

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'output/AgentPay_Nexus_Interim_Report_Academic_Revision'
OUT=ROOT/'output/AgentPay_Nexus_Chapter_1_Targeted_Review'
QA=ROOT/'tmp/chapter_1_targeted_review'
assert not OUT.exists(),'Never overwrite a review copy'
OUT.mkdir();QA.mkdir(parents=True,exist_ok=True)
src=BASE/'AgentPay_Nexus_Interim_Report_Revised.docx'
dst=OUT/'AgentPay_Nexus_Interim_Report_Chapter_1_Review.docx'
sources=[src,src.with_suffix('.pdf'),Path(r'C:/Users/USER/Desktop/30_AgentOps_Final Proposal.pdf'),Path(r'C:/Users/USER/Downloads/UI wireframes.zip')]
sources+=list((ROOT/'output/AgentPay_Nexus_Final_UML_Corrected').glob('*/*.drawio'))
hashes={str(p.resolve()):hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}
(QA/'source_hashes.json').write_text(json.dumps(hashes,indent=2),encoding='utf-8')
d=Document(src)
start=next(i for i,p in enumerate(d.paragraphs) if p.style.name=='Heading 1' and p.text.startswith('Chapter 1\n'))
end=next(i for i,p in enumerate(d.paragraphs) if i>start and p.style.name=='Heading 1')
assert start==194 and end==217
edits={
198: ('1.2 Background and motivation',
 'In the Shopper workspace prototype, a request for an in-stock wireless headset under $150 leads to a sample $128 offer from TechZone LK. Selecting this offer still leaves a separate decision: whether to authorize that exact purchase. AgentPay Nexus places this decision in the Secure Wallet, where the shopper reviews the merchant, item, quantity, amount, expiry and constraints before approving or rejecting it [2].',
 'Replaces the hypothetical shopping example with the actual prototype request and sample offer. It connects those values to the Wallet approval requirement instead of making a general claim about conversational shopping.',
 'Shopper workspace HTML: request, TechZone LK, $150 budget and $128 sample offer; trusted purchase-review HTML: item, quantity and approval controls; final proposal physical pp. 5 and 9, FR-02 and FR-07. Prices are prototype data, not a completed transaction.'),
199: ('1.2 Background and motivation',
 'The Agentic Payment Protocol (AP2) links checkout and payment authorization through verifiable evidence. Agent2Agent (A2A) and the Model Context Protocol (MCP) address communication and tool access [1, 6, 8]. In AgentPay Nexus, the Shopping Agent may interpret a request and obtain product information, but Merchant code must check price and stock, and Bank code must check funds and limits. The proposal requires these decisions to remain deterministic, so a model response cannot override a failed check [2].',
 'Keeps the existing protocol explanation and citations. The changed portion names the exact services and checks covered by the deterministic-control requirement, giving a reason for the project boundary rather than repeating its mock setting.',
 'Final proposal physical pp. 4-6, 9-10: system operation, FR-05, FR-11 and NFR-02; Shopping Agent Use Case model: discovery and Wallet handoff. Existing references [1], [6] and [8] retained without new protocol claims.'),
201: ('1.3 Problem and project scope',
 'Once the shopper approves a checkout, its terms must remain bound to the payment request. A changed price requires renewed Wallet review. Expired or altered evidence, or insufficient funds, must produce a rejection or decline that the shopper can understand. A retry needs different handling: the Bank must avoid another debit or ledger entry, while the Merchant must avoid completing the order again. The design links the original shopping request, checkout and payment result through identifiers and audit events so that the team can trace where a purchase was accepted or stopped [2].',
 'Preserves the original failure cases but explains the responsibility behind them. In particular, it distinguishes Bank replay protection from Merchant order-completion protection and explains what the audit trail is intended to establish.',
 'Final proposal physical pp. 5, 9-10: FR-10-FR-16, NFR-03, NFR-05 and NFR-13; corrected Merchant and Bank Sequence models: matching replay, conflict rejection, one execution and completeOrder once. No runtime guarantee is claimed.'),
211: ('1.5 Proposed solution and interim position',
 'The proposed flow starts with the Shopping Agent obtaining product information from Merchant and handing the selected checkout to Wallet for review. Wallet provides the approval screen and prepares payment evidence for the approved checkout. The Mock Bank owns account and payment checks; Merchant must validate the returned result before completing the order. Every component submits its outcome to Audit. The selected stack uses React and TypeScript for the frontend, Python services and PostgreSQL for storage. Choreo remains the proposed primary deployment environment, with Docker Compose as the fallback [2].',
 'Names the Audit service and the selected technologies instead of using broad labels such as typed frontend and transactional storage. It retains the important condition that Merchant validates the payment result, and presents the whole paragraph as a proposed flow.',
 'Final proposal physical pp. 5-6 and 9: selected stack, deployment, FR-07-FR-14; Merchant Sequence model: Wallet evidence, Bank authorization and Merchant result validation. This does not assign the unresolved CheckoutMandate signing role.'),
212: ('1.5 Proposed solution and interim position',
 'At this interim stage, the available artefacts are the requirements, the corrected UML models and eleven HTML interface prototypes. The screens cover shopping and checkout, Wallet review, Bank decisions, audit traces and demonstration controls. They contain sample balances, receipts and verification states, with local interactions such as simulated approval or a changed checkout price. These screens allow the proposed journey to be reviewed, but they do not demonstrate persistent transactions or connected backend services. Database implementation, service integration and measured testing remain unfinished.',
 'Replaces a broad progress statement with an inventory of the artefacts that actually exist and examples of their local behavior. The distinction between a displayed sample outcome and an implemented service is preserved without repeating the same qualification in every sentence.',
 'Latest local UML package and eleven code.html files in UI wireframes.zip; approval function simulateApproval(), verifier triggerTamperSimulation(), and admin screen text stating that its controls are UI-only. Current confirmed progress remains UML/design and UI prototypes; no new implementation or test result is inferred.')
}

W='http://schemas.openxmlformats.org/wordprocessingml/2006/main';ns={'w':W}
with ZipFile(src) as z:
 xml=z.read('word/document.xml');tree=E.fromstring(xml)
 pars=tree.find('w:body',ns).findall('w:p',ns)
 assert len(pars)==len(d.paragraphs)
 before_nodes=[E.tostring(p,method='c14n') for p in pars]
 record=[]
 for i,(section,after,why,evidence) in edits.items():
  p=pars[i];before=d.paragraphs[i].text
  texts=p.findall('.//w:t',ns)
  assert ''.join(x.text or '' for x in texts)==before
  assert not p.findall('.//w:fldChar',ns) and not p.findall('.//w:drawing',ns)
  ppr=E.tostring(p.find('w:pPr',ns),method='c14n') if p.find('w:pPr',ns) is not None else None
  texts[0].text=after
  for t in texts[1:]:t.text=''
  assert (E.tostring(p.find('w:pPr',ns),method='c14n') if p.find('w:pPr',ns) is not None else None)==ppr
  record.append({'paragraph_index':i,'section':section,'before':before,'after':after,'improvement':why,'evidence':evidence})
 for i,p in enumerate(pars):
  if i not in edits:assert E.tostring(p,method='c14n')==before_nodes[i]
 patched=E.tostring(tree,xml_declaration=True,encoding='UTF-8',standalone=True)
 with ZipFile(dst,'w') as out:
  for entry in z.infolist():out.writestr(entry,patched if entry.filename=='word/document.xml' else z.read(entry.filename))

with ZipFile(src) as a,ZipFile(dst) as b:
 assert a.namelist()==b.namelist()
 assert [n for n in a.namelist() if a.read(n)!=b.read(n)]==['word/document.xml']
 assert b.testzip() is None
review=Document(dst)
assert len(d.paragraphs)==len(review.paragraphs)
assert [i for i,(a,b) in enumerate(zip(d.paragraphs,review.paragraphs)) if a.text!=b.text]==list(edits)
assert len(review.tables)==36 and len(review.inline_shapes)==23
assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==v for p,v in hashes.items())
(QA/'five_paragraph_changes.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8')

parts=['# Chapter 1 targeted revision for review','','Baseline: the current 89-page academic revision. Only the five paragraphs below were changed. Ten other Chapter 1 paragraphs, including the five objectives, were checked and retained. Chapter 2 onward, preliminary pages, references, figures, tables, styles and section settings were not edited.','','Each example identifies an evidence-based change in explanation, rather than a change made solely to vary the wording. Existing protocol citations are retained; added [2] citations refer to the report\'s existing final-proposal entry.']
for n,row in enumerate(record,1):
 parts += [f'## {n}. {row["section"]}','','**Before**','',row['before'],'','**After**','',row['after'],'','**Substantive improvement**','',row['improvement'],'','**Evidence checked**','',row['evidence'],'']
parts+=['## Review boundary','','No personal experience, implemented backend behavior, deployed service or testing achievement has been added. The $150 budget and $128 price are explicitly prototype data. The existing mandate-signing discrepancy is not resolved by these Chapter 1 edits. Chapter 2 has not been revised and will remain untouched until Chapter 1 is reviewed and approved.','']
(OUT/'Chapter_1_Before_and_After.md').write_text('\n'.join(parts),encoding='utf-8')

claims={
196:('Project identity, mentor context and approval-based purpose.','Proposal physical pp. 1-5; FR-07 on p. 9.','Keep: already specific and appropriately qualified.'),
198:('The prototype offer does not itself constitute approval of an exact purchase.','Shopper and Wallet HTML; FR-02 and FR-07.','Edit: replace the generic example with the actual sample request and offer.'),
199:('Protocols have distinct roles; business checks remain deterministic.','Proposal physical pp. 4-6; NFR-02 on p. 10; Agent Use Case.','Edit only the project-application explanation; preserve protocol sentences and citations.'),
201:('Failures and retries must preserve bound terms, one execution and traceable outcomes.','FR-10-FR-16; NFR-03/05/13; Merchant and Bank Sequence models.','Edit: connect the failure cases to concrete component responsibilities.'),
202:('Baseline scope uses mock assets, excludes live payments and treats unattended purchasing as stretch work.','Proposal Section 3, physical p. 4.','Keep: precise scope and exclusions; no stylistic change needed.'),
204:('Project aim is user-controlled, traceable agent-assisted payment.','Proposal Aim, physical p. 5.','Keep: source-aligned statement with existing [2] citation.'),
205:('O1 covers research, needs and payment failure cases.','Proposal O1, physical p. 5.','Keep: an objective, not a claim of completion.'),
206:('O2 covers protocol/technology evaluation, interfaces and design.','Proposal O2, physical p. 5.','Keep: retained scope; no completed evaluation result inferred.'),
207:('O3 covers implementation, integration and delivery pipeline.','Proposal O3, physical p. 5.','Keep: intended objective, not achieved implementation.'),
208:('O4 covers functional and quality evaluation.','Proposal O4, physical p. 5.','Keep: no new test or study result.'),
209:('O5 covers reports, contributions, deployment guide and demonstration.','Proposal O5, physical p. 5.','Keep: work objective, not evidence of completion.'),
211:('Five-component purchase flow and selected implementation stack.','Proposal operation and stack, physical pp. 5-6; Merchant Sequence.','Edit: identify specific technologies and Audit ownership; retain proposed status.'),
212:('Current artefacts are design/UML and eleven locally simulated HTML screens.','Local UML files and all eleven HTML files; sampled approval/tamper/admin scripts; confirmed interim status.','Edit: describe actual evidence and its limits rather than a broad progress statement.'),
214:('Report structure describes Chapters 2-7 and Appendices A-E.','Actual unchanged headings and appendix contents in the baseline DOCX.','Keep: accurate navigation text; no unnecessary rewrite.'),
216:('The interim design/prototypes address approval and traceability; integration remains incomplete.','Proposal scope; local models and HTML; current implementation boundary.','Keep: proportionate chapter summary and required transition to the next chapter.')
}
audit=['# Chapter 1 paragraph evidence audit','','Reviewed 20 October 2026. PDF references below use physical file pages, not the proposal\'s printed page labels. Each non-heading paragraph in Chapter 1 is covered; O1-O5 are separate paragraphs.','','| Section / paragraph | Main factual claim | Evidence checked | Decision |','|---|---|---|---|']
for i,(claim,evidence,decision) in claims.items():
 label=next((row['section'] for row in record if row['paragraph_index']==i), 'Objective '+d.paragraphs[i].text[:2] if 205<=i<=209 else '1.1 Introduction' if i==196 else '1.3 Scope' if i==202 else '1.4 Aim' if i==204 else '1.6 Report structure' if i==214 else '1.7 Summary')
 audit.append('| '+' | '.join([label,claim,evidence,decision])+' |')
audit+=['','## Claims and limits','','The protocol descriptions in paragraph 1.2 are retained from the current report and checked for consistency with the proposal; this targeted edit is not a new independent conformance audit of the external protocols. The selected technology stack is a proposal choice, not proof that the eleven HTML screens were built as an integrated React/Python/PostgreSQL application. UI figures and labels are not treated as execution or test evidence.','','No contradiction was silently resolved. The current report\'s unresolved CheckoutMandate signing-role issue remains in its existing sections. No UML source file was edited.','']
(OUT/'Chapter_1_Paragraph_Audit.md').write_text('\n'.join(audit),encoding='utf-8')
shutil.copy2(dst,QA/'Full_Report_Review.docx')
print('Changed paragraphs:',list(edits))
print('Reviewed unchanged paragraphs:',len(claims)-len(edits))
print('Only changed ZIP part: word/document.xml; all non-target paragraphs unchanged.')
print(dst)
