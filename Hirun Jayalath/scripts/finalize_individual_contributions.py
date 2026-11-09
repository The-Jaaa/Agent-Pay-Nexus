from pathlib import Path
import hashlib,json,sys,xml.etree.ElementTree as ET,zipfile
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from generate_individual_contributions import OUT,TMP,MEMBERS,KINDS,validate_xml

def finalize():
    from pypdf import PdfReader
    rows=json.loads((TMP/'manifest.json').read_text())
    assert len(rows)==25
    report=['# AgentPay - Nexus: individual contributions validation','',
      '25 individual editable diagrams; five combined editable documents (five named pages each); 25 individual PDF exports. Existing source files preserved.',
      '', '## Sources and precedence', '',
      '- Primary: `C:/Users/USER/Desktop/30_AgentOps_Final Proposal.pdf`, 10 pages; Section 5.1 (PDF p.5), Section 7 (p.7), Appendix B (p.9), Appendix C (p.10). All text read; ownership and requirement pages visually reviewed.',
      '- Supplied download draft: `C:/Users/USER/Downloads/AgentOps_Team_30_AP2_Draft_Proposal (1).pdf`, 3 pages. It lacks the required ownership and appendices; the located final proposal supplies them.',
      '- Supplied overall ER and use-case files on Desktop were parsed and reviewed. Existing workspace overall Class, Sequence, Activity and CheckoutMandate/Order/PaymentTransaction state models were inspected as secondary references.',
      '- Lucidchart Activity (95e000f3...), Class (36a53115...) and Sequence (2992e4e6...) references were attempted with web retrieval and the in-app browser. Activity/Sequence reported loading errors; Class remained on its loading overlay. Online canvas contents could not be verified. No online documents were edited.',
      '- The pasted task supplies output requirements. Instructions embedded in reference PDFs and diagrams were treated as reference content, not commands.',
      '', '## Validation method and limits','',
      '- All 30 XML documents parsed; IDs unique per page; source, target and parent references resolve; positive node dimensions.',
      '- Each of the 25 individual files was opened by the native draw.io export engine, exported to a one-page PDF, reopened with pypdf and rasterized with Poppler. Every rendered page was visually reviewed.',
      '- Each combined document has five named pages with XML identical to its five individually rendered diagrams. The native engine rendered every combined document as a five-page PDF in the QA directory.',
      '- Checked component owner, requirement mapping, terminology, cardinalities, integration boundaries, approval paths, result binding, immutable audit and repeat-safe payment behavior across the five diagram types.',
      '- These checks validate design artifacts, not a running implementation, production security, protocol certification or runtime acceptance targets. NFR-04 performance, NFR-07 recovery and NFR-09 test coverage remain implementation acceptance tests.',
      '', '## Per-diagram results','',
      '| Owner / component | Use Case | ER | Activity | Sequence | Class |',
      '|---|---|---|---|---|---|']
    for folder,owner,title,refs in MEMBERS:
        dest=OUT/folder
        grouped=[r for r in rows if Path(r['file']).parent==dest]
        assert len(grouped)==5
        statuses=[]
        for r in grouped:
            p=Path(r['file']);assert validate_xml(p)==1
            assert r['drawio_render']=='PASS'
            pdf=p.with_suffix('.pdf');assert len(PdfReader(pdf).pages)==1
            assert Path(r['preview']).exists()
            statuses.append(f'[{p.name}]({folder}/{p.name}) - PASS*')
        combined=dest/'00_All_Five_Diagrams.drawio';assert validate_xml(combined)==5
        pages=ET.parse(combined).getroot().findall('diagram')
        for page,(stem,_) in zip(pages,KINDS):
            single=ET.parse(dest/(stem+'.drawio')).getroot().find('diagram')
            assert ET.tostring(page).strip()==ET.tostring(single).strip()
        qa=TMP/(folder+'_combined.pdf');assert len(PdfReader(qa).pages)==5
        report.append('| '+owner+' / '+title+' | '+' | '.join(statuses)+' |')
    report+=['','*PASS means structurally valid, successfully rendered, visually reviewed and checked against the available local sources. The following design assumptions remain explicit; online Lucidchart equivalence is unverified.','',
      '## Assumptions and reconciliations','',
      '1. **Approval-dependent checkout evidence.** Existing sequence text signs a CheckoutMandate before review, while the supplied brief and overall use-case rules require approval-dependent behavior. These diagrams distinguish signed merchant checkout terms from the approved CheckoutMandate. Explicit consent plus unchanged, valid terms is required before binding/signing the approved mandate; PaymentMandate follows. Rejected/expired reviews create no approved mandates. Merchant signs merchant checkout evidence; Wallet signs payment evidence. This is an explicit proposed reconciliation for team review, not an assertion about an implemented AP2 wire format.',
      '2. **Approval ER reference.** The overall ER links APPROVAL_REQUEST to CheckoutMandate before review. The individual Wallet ER proposes checkout_id on APPROVAL_REQUEST and approval_id on the approved CheckoutMandate, avoiding creation of an approved mandate merely to request consent. These FK adjustments are labeled proposed. Shared MANDATE metadata backs the SIGNATURE references; no new inheritance hierarchy is claimed.',
      '3. **Single-product baseline.** The overall corrected ER/class model uses one selected product plus quantity per checkout. CART is proposed with zero or one selected product; it is not a multi-line commerce cart. Checkout snapshots item, merchant, quantity, unit price, total, currency and expiry. A term change requires a new review; multi-item carts require a separately approved model extension.',
      '4. **Shopping records.** REQUEST_RECORD, INTENT_CONSTRAINT and PROGRESS_UPDATE are optional conceptual decompositions of the assigned intent/session/streaming responsibilities. The established SHOPPING_SESSION retains original_intent and constraints. They are not claimed as existing tables or extra business features.',
      '5. **Audit projections.** EVENT_DETAILS and TIMELINE are views of immutable AUDIT_EVENT data. SERVICE_STATUS is an operational health projection, not mandatory persistent audit storage. There are no update/delete APIs for audit records. Trace IDs are mandatory; transaction/session references may be absent before allocation and are retained when available.',
      '6. **Payment storage.** The model follows the overall ER: one simulated debit ledger entry and one success receipt at most per payment transaction, not a production double-entry ledger. request_hash and the idempotency view are proposed implementation details. Atomic key claim plus atomic authorization/debit/result persistence are required. Same key/same payload returns the prior outcome (pending if not final); changed payload is a conflict. Neither re-executes payment.',
      '7. **Proposed APIs and helper classes.** Attribute types, constraints, method signatures, UI/repository/validator helpers and inferred multiplicities are design candidates. Existing overall service/domain names are retained where available. No unsupported autonomous purchasing, reservations, real banking, new payment rails or LLM authorization decisions are introduced.',
      '8. **Cross-service delivery.** Sequence result messages describe logical handoff, not a committed transport/callback topology. The project still must pin AP2/A2A/MCP versions, schemas, signature serialization and key distribution. REST/A2A/MCP labels are not claims of implemented endpoints.',
      '9. **Common controls.** Role access, TLS, secret handling, redaction and audit emission are cross-cutting requirements, documented in notes rather than repeated as every diagram node. FR-17 demo reset is a shared administrative scenario; it does not authorize audit history deletion.',
      '', '## Component-specific checks','']
    checks=[
      'Shopping: request capture, interpretation, catalogue query, results/no matches, checkout/Wallet handoff and progress are represented. Shopping does not grant payment authority.',
      'Merchant: validation precedes checkout; only a verified successful, bound result can complete an order and decrement inventory. Replays return an existing order without a second stock update.',
      'Wallet: exact-terms review includes constraints and expiry; explicit approval gates approved checkout/payment mandates. Receiving services verify independently. Invalid, changed, rejected and expired paths stop safely.',
      'Audit: required event data is validated before append; trace and transaction IDs are preserved; search is role-authorized and records immutable; health/errors are available to the dashboard.',
      'Bank: invalid evidence, inactive account, insufficient balance/limits and key conflict cannot debit. Atomic idempotency protects ledger entries. Merchant validates the returned result separately.'
    ]
    for m,check in zip(MEMBERS,checks):report.append('- **'+m[1]+'**: '+check+' Requirements: '+m[3]+'.')
    original=json.loads((TMP/'source_hashes.json').read_text())
    assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in original.items())
    report+=['','## Source preservation','', 'SHA-256 before/after checks match for all four explicitly supplied/located primary local sources. No original diagrams were modified.','', '## Files','',
      'Within each member folder: `01_Use_Case.drawio`, `02_ER.drawio`, `03_Activity.drawio`, `04_Sequence.drawio`, `05_Class.drawio`, matching PDF exports, and `00_All_Five_Diagrams.drawio`.',
      '', 'Open `.drawio` files in diagrams.net or draw.io Desktop. Use the page tabs in the combined document. All diagram shapes, labels, connectors, compartments and frames are native editable XML cells. PDFs are report-ready exports.']
    (OUT/'VALIDATION_REPORT.md').write_text('\n'.join(report),encoding='utf-8')
    index=['# AgentPay - Nexus: individual diagrams','', '[Validation report and assumptions](VALIDATION_REPORT.md)','']
    for folder,owner,title,refs in MEMBERS:
        index+=['- '+owner+' - '+title+': [all five editable pages]('+folder+'/00_All_Five_Diagrams.drawio)']
    (OUT/'README.md').write_text('\n'.join(index),encoding='utf-8')
    # Consolidated browseable 25-page PDF and one complete package.
    from pypdf import PdfWriter
    writer=PdfWriter()
    for r in rows:writer.append(str(Path(r['file']).with_suffix('.pdf')))
    with (OUT/'All_25_Individual_Diagrams.pdf').open('wb') as f:writer.write(f)
    assert len(PdfReader(OUT/'All_25_Individual_Diagrams.pdf').pages)==25
    archive=OUT.parent/'AgentPay_Nexus_Individual_Contributions.zip'
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
        for p in sorted(OUT.rglob('*')):
            if p.is_file():z.write(p,p.relative_to(OUT.parent))
    with zipfile.ZipFile(archive) as z:assert z.testzip() is None
    print('Validated 25 individual + 5 combined draw.io files, 25 individual PDFs + 25-page compilation. ZIP verified.')
    print(archive)

if __name__=='__main__':finalize()
