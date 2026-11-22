from pathlib import Path
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle, KeepTogether
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

ROOT = Path(r'C:\Users\USER\Documents\ChatGPT\proj')
OUT = ROOT / 'tmp/pdfs/AgentPay_Nexus_Unsigned_Updated.pdf'
for name, filename in [('TNR','times.ttf'),('TNR-Bold','timesbd.ttf'),('TNR-Italic','timesi.ttf'),('TNR-BoldItalic','timesbi.ttf')]:
    pdfmetrics.registerFont(TTFont(name, str(Path(r'C:\Windows\Fonts') / filename)))
pdfmetrics.registerFontFamily('TNR', normal='TNR', bold='TNR-Bold', italic='TNR-Italic', boldItalic='TNR-BoldItalic')
W, H = A4
CW = W - 30*mm
styles = {
 'body': ParagraphStyle('body',fontName='TNR',fontSize=12,leading=18,spaceAfter=7,alignment=TA_LEFT),
 'heading': ParagraphStyle('heading',fontName='TNR-Bold',fontSize=12,leading=18,spaceBefore=12,spaceAfter=7,keepWithNext=True),
 'sub': ParagraphStyle('sub',fontName='TNR-Bold',fontSize=12,leading=18,spaceBefore=8,spaceAfter=6,keepWithNext=True),
 'cell': ParagraphStyle('cell',fontName='TNR',fontSize=12,leading=16,spaceAfter=0),
 'cap': ParagraphStyle('cap',fontName='TNR-Bold',fontSize=12,leading=18,spaceBefore=6,spaceAfter=7,keepWithNext=True),
 'center': ParagraphStyle('center',fontName='TNR',fontSize=12,leading=18,alignment=TA_CENTER,spaceAfter=10),
 'title': ParagraphStyle('title',fontName='TNR-Bold',fontSize=14,leading=18,alignment=TA_CENTER,spaceAfter=10),
 'ref': ParagraphStyle('ref',fontName='TNR',fontSize=8.5,leading=10,spaceAfter=2,leftIndent=12,firstLineIndent=-12),
 'gantt': ParagraphStyle('gantt',fontName='TNR',fontSize=10.5,leading=12.5,spaceAfter=0),
 'gantt_head': ParagraphStyle('gantt_head',fontName='TNR-Bold',fontSize=9.5,leading=11,alignment=TA_CENTER,spaceAfter=0),
 'milestone': ParagraphStyle('milestone',fontName='TNR',fontSize=10.5,leading=12.5,spaceAfter=0),
 'compact': ParagraphStyle('compact',fontName='TNR',fontSize=9.5,leading=11,spaceAfter=0),
 'compact_head': ParagraphStyle('compact_head',fontName='TNR-Bold',fontSize=9.5,leading=11,spaceAfter=0),
 'related': ParagraphStyle('related',fontName='TNR',fontSize=9,leading=10,spaceAfter=0),
 'related_head': ParagraphStyle('related_head',fontName='TNR-Bold',fontSize=9,leading=10,spaceAfter=0),
 'work': ParagraphStyle('work',fontName='TNR',fontSize=10.5,leading=13,spaceAfter=0),
 'work_head': ParagraphStyle('work_head',fontName='TNR-Bold',fontSize=10.5,leading=13,spaceAfter=0),
 'req': ParagraphStyle('req',fontName='TNR',fontSize=10.5,leading=13,spaceAfter=0),
 'req_head': ParagraphStyle('req_head',fontName='TNR-Bold',fontSize=10.5,leading=13,spaceAfter=0),
}
story=[]
def p(s,kind='body'):
    obj=Paragraph(s,styles[kind]); story.append(obj); return obj
def h(s): p(s,'heading')
def sub(s): p(s,'sub')
def gap(n): story.append(Spacer(1,n))
def br(): story.append(PageBreak())
def tab(rows, widths, header=True, border=True):
    cells=[[Paragraph(str(v),styles['cell']) for v in row] for row in rows]
    t=Table(cells,colWidths=widths,hAlign='CENTER',repeatRows=1 if header else 0)
    cmds=[('VALIGN',(0,0),(-1,-1),'MIDDLE'),('LEFTPADDING',(0,0),(-1,-1),8),('RIGHTPADDING',(0,0),(-1,-1),8),('TOPPADDING',(0,0),(-1,-1),7),('BOTTOMPADDING',(0,0),(-1,-1),7)]
    if border: cmds.append(('GRID',(0,0),(-1,-1),0.45,colors.HexColor('#BFC3C7')))
    if header: cmds.append(('BACKGROUND',(0,0),(-1,0),colors.HexColor('#E9EDF1')))
    t.setStyle(TableStyle(cmds)); story.append(t); return t

# Front matter follows the supplied faculty layout.
gap(48*mm)
p('Project Proposal','title')
p('<b>Level 2</b>','center')
gap(14*mm)
p('AgentPay - Nexus','title')
p('AP2 End-to-End Agentic Payment Web Application<br/>Reference Implementation','center')
gap(14*mm)
p('AgentOps<br/>Group 30','center')
gap(26*mm)
p('Faculty of Information Technology<br/>University of Moratuwa','center')
p('2026','center')
br()

gap(18*mm)
p('Project Proposal','title')
p('<b>Level 2</b>','center')
gap(6*mm)
p('AgentPay - Nexus','title')
p('AP2 End-to-End Agentic Payment Web Application<br/>Reference Implementation','center')
p('AgentOps<br/>Group 30','center')
gap(8*mm)
members=[['<b>Index number</b>','<b>Name</b>'],['[REDACTED:student-id]','Jayalath J.H.P.H.K.'],['[REDACTED:student-id]','Dahamsa WKMS'],['[REDACTED:student-id]','Seneviratne MVTP'],['[REDACTED:student-id]','Udeshika P S'],['[REDACTED:student-id]','Kamburawala K.K.D.S.V.']]
t=tab(members,[38*mm,83*mm],header=False,border=False)
for row in t._cellvalues:
    for cell in row: cell.style=ParagraphStyle('member',parent=styles['cell'],alignment=TA_CENTER)
gap(11*mm)
p('Academic Supervisor<br/><b>Ms. Nipuni Chandamali</b>','center')
gap(5*mm)
signature_label=ParagraphStyle('signature_label',fontName='TNR',fontSize=10,leading=12,alignment=TA_CENTER,spaceAfter=0)
signature=Table([
 [Paragraph('',signature_label)],
 [Paragraph('Academic Supervisor Signature',signature_label)],
],colWidths=[68*mm],rowHeights=[9*mm,5*mm],hAlign='CENTER')
signature.setStyle(TableStyle([
 ('LINEBELOW',(0,0),(0,0),0.8,colors.black),
 ('LEFTPADDING',(0,0),(-1,-1),0),('RIGHTPADDING',(0,0),(-1,-1),0),
 ('TOPPADDING',(0,0),(-1,-1),0),('BOTTOMPADDING',(0,0),(-1,-1),0),
 ('VALIGN',(0,0),(-1,-1),'MIDDLE'),
]))
story.append(signature)
gap(5*mm)
p('Industry Mentor Organization<br/>WSO2','center')
gap(6*mm)
p('Faculty of Information Technology<br/>University of Moratuwa','center')
p('2026','center')
br()

gap(12*mm)
p('Table of Contents','title')
gap(12*mm)
toc=[('1 Introduction','1'),('2 Background and Motivation','1'),('    2.1 Background Research','1'),('3 Problem in Brief and Scope','1'),('4 Aim and Objectives','1'),('5 Proposed Solution','2'),('    5.1 System Operation','2'),('    5.2 Technologies and Development Method','2'),('    5.3 Development and Testing Tools','3'),('    5.4 Evaluation and Feasibility','3'),('6 Resource Requirements','3'),('7 Work Distribution','4'),('8 References','4'),('Appendix A Plan of Action and Timeline','5'),('Appendix B Functional Requirements','6'),('Appendix C Non-Functional Requirements','7')]
for label,page in toc:
    a=Paragraph(label.replace('    ','&#160;&#160;&#160;&#160;'),styles['body'])
    b=Paragraph(page,ParagraphStyle('tocpage',parent=styles['body'],alignment=2))
    row=Table([[a,b]],colWidths=[CW-15*mm,15*mm])
    row.setStyle(TableStyle([('LEFTPADDING',(0,0),(-1,-1),0),('RIGHTPADDING',(0,0),(-1,-1),0),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5)]))
    story.append(row)
br()

# Body page 1.
h('1 Introduction')
p('AgentPay - Nexus is an agent-assisted payment reference system proposed by AgentOps, Group 30, for IN 2901 with WSO2 as industry mentor. A shopper will describe a purchase, review the checkout, approve payment through a secure wallet and receive a mock-bank decision and receipt. Using the Agentic Payment Protocol (AP2), the system will link the request to the transaction through verifiable evidence [3].')
h('2 Background and Motivation')
p('A request such as "find a headset within my budget" does not authorize an exact payment. Product, price, merchant, consent and payment authority must remain consistent across services. AP2 defines checkout and payment mandates, receipts and verification responsibilities [3]. Agent2Agent (A2A) supports agent communication [1], while the Model Context Protocol (MCP) provides access to tools and data [4].')
sub('2.1 Background Research')
p('Research reviewed AP2, A2A and MCP. AP2 separates intent from checkout and payment authorization through linked mandates and receipts [3]; A2A covers agent task exchange [1]; and MCP provides controlled tool and data access [4]. Payment decisions therefore remain deterministic outside the language model.')
p('Table 1 Similar projects and protocols','cap')
related_rows=[
 ['<b>Related project</b>','<b>Relevant capability</b>','<b>Relationship to AgentPay - Nexus</b>'],
 ['Google AP2 samples [6]','AP2 SDK, scenarios and web client.','Closest baseline; Nexus adds separate Merchant, Wallet, Mock Bank and Audit services with Choreo delivery.'],
 ['ACP / Instant Checkout [7]','Confirmed chat checkout, scoped tokens and merchant control.','Similar human-present flow; Nexus emphasizes AP2 mandates, mock-bank verification and audit.'],
 ['x402 protocol [8]','Paid-resource protocol with facilitator verification and settlement.','Similar replay and verification controls; Nexus models retail checkout rather than resource payment.'],
]
related_data=[]
for row_index,row in enumerate(related_rows):
    style=styles['related_head'] if row_index==0 else styles['related']
    related_data.append([Paragraph(value,style) for value in row])
related_table=Table(related_data,colWidths=[42*mm,66*mm,72*mm],hAlign='CENTER',repeatRows=1)
related_table.setStyle(TableStyle([
 ('GRID',(0,0),(-1,-1),0.45,colors.HexColor('#BFC3C7')),
 ('BACKGROUND',(0,0),(-1,0),colors.HexColor('#E9EDF1')),
 ('VALIGN',(0,0),(-1,-1),'MIDDLE'),
 ('LEFTPADDING',(0,0),(-1,-1),4),('RIGHTPADDING',(0,0),(-1,-1),4),
 ('TOPPADDING',(0,0),(-1,-1),3),('BOTTOMPADDING',(0,0),(-1,-1),3),
]))
story.append(related_table)
gap(4)
p('The comparison supports explicit approval, signed evidence, idempotency and an auditable transaction trail. Choreo is the managed target [5], with Docker Compose as the fallback [2].')
h('3 Problem in Brief and Scope')
p('The project will link conversational intent, approved checkout and payment execution across five components: Shopping Agent; Merchant and Cart; Secure Wallet and Mandates; Mock Bank and Payment; and Audit, Transaction and Monitoring. Scope includes catalogue search, price and inventory checks, explicit approval, signed evidence, mock authorization, receipts and searchable audit records.')
p('All identities, products and funds are simulated. Live banking, real payments and production certification are excluded. Purchasing without the user present is a stretch goal after baseline acceptance. Protocol versions will be pinned before implementation. WSO2 Choreo is the primary deployment target, subject to the tools and access provided by WSO2; Docker Compose remains the local development and fallback option.')
h('4 Aim and Objectives')
p('<b>Aim:</b> To develop a secure agent-assisted payment reference system using AP2, web services and deterministic validation to preserve user control and traceable authorization from shopping intent to receipt.')
for text in [
 'O1. Study agentic commerce, existing approaches, stakeholder needs and payment failure scenarios.',
 'O2. Evaluate AP2, A2A, MCP and supporting technologies; define versioned interfaces and the complete system design.',
 'O3. Implement and integrate the five components, evidence chain and automated build, test and deployment pipeline.',
 'O4. Evaluate functional correctness, security, reliability, performance and usability against defined acceptance criteria.',
 'O5. Complete the reports, individual contribution records, deployment guide and final demonstration.'
]: p(text)

# Body page 2.
h('5 Proposed Solution')
sub('5.1 System Operation')
p('The Shopping Agent records the request and constraints and queries the Merchant catalogue. The Merchant validates price and stock and signs checkout evidence. The agent sends mandates to the Wallet for approval. The Wallet is the trusted review surface and mock credential provider; the Mock Bank performs simulated payment processing.')
p('The Wallet displays the exact terms and obtains approval before producing signed evidence. The Merchant and Bank verify signatures, expiry, identities and checkout binding. The Bank checks balance, limits and idempotency and records one decision. The Merchant completes the order only after a valid result. Changed terms require renewed approval; failures return a structured rejection or pending state.')
p('Every component records actor, time, trace and transaction IDs, action and outcome. The audit dashboard supports search and service health. Deterministic code validates price, stock, signatures, balances and state changes; the language model cannot override these controls.')
sub('5.2 Technologies and Development Method')
p('Table 2 summarizes the selected technologies and their roles. Development uses short sprints, Git, reviews and automated tests. Subject to WSO2 access, Choreo is the primary CI/CD and deployment environment [5]; Docker Compose supports local integration, demonstrations and fallback deployment [2].')
p('Table 2 Technology stack and purpose','cap')
technology_rows=[
 ['<b>Area</b>','<b>Selected technology</b>','<b>Purpose</b>'],
 ['Web frontend','React, TypeScript, Tailwind CSS','Reusable, typed and responsive interfaces.'],
 ['Real-time updates','WebSockets; SSE where appropriate','Stream agent, checkout, approval, payment and audit status.'],
 ['Backend services','Python 3.11+, FastAPI, Pydantic','Typed asynchronous APIs, validation and OpenAPI documentation.'],
 ['Data','PostgreSQL','Transactional carts, inventory, balances, ledgers and evidence metadata.'],
 ['Agent and protocols','Provider-neutral LLM adapter; AP2, A2A, MCP, REST/JSON','Interpret shopping intent while using versioned evidence and interoperable interfaces.'],
 ['Identity and security','OIDC/OAuth 2.0, JWT/SD-JWT-compatible evidence, signatures, TLS, RBAC','Authenticate participants, restrict privileges and protect mandate integrity.'],
 ['Observability','Structured logs, trace IDs, metrics and audit-event store','Reconstruct transactions and diagnose component health and failures.'],
 ['Deployment','WSO2 Choreo primary; Docker Compose fallback','Managed CI/CD and deployment with reproducible local operation.'],
]
technology_data=[]
for row_index,row in enumerate(technology_rows):
    style=styles['compact_head'] if row_index==0 else styles['compact']
    technology_data.append([Paragraph(value,style) for value in row])
technology_table=Table(technology_data,colWidths=[31*mm,62*mm,87*mm],hAlign='CENTER',repeatRows=1)
technology_table.setStyle(TableStyle([
 ('GRID',(0,0),(-1,-1),0.45,colors.HexColor('#BFC3C7')),
 ('BACKGROUND',(0,0),(-1,0),colors.HexColor('#E9EDF1')),
 ('VALIGN',(0,0),(-1,-1),'MIDDLE'),
 ('LEFTPADDING',(0,0),(-1,-1),4),('RIGHTPADDING',(0,0),(-1,-1),4),
 ('TOPPADDING',(0,0),(-1,-1),3),('BOTTOMPADDING',(0,0),(-1,-1),3),
]))
story.append(technology_table)
gap(5)
tools_rows=[
 ['<b>Area</b>','<b>Tools</b>','<b>Use in the project</b>'],
 ['Source control and delivery','Git, GitHub, GitHub Issues; WSO2 Choreo; Docker Compose','Manage branches, reviews and tasks; automate builds and deployment; reproduce the system locally.'],
 ['Backend code quality','Ruff and mypy','Check Python style, common defects and type consistency in FastAPI services.'],
 ['Frontend code quality','TypeScript compiler, ESLint and Prettier','Check types and maintain consistent React and TypeScript code.'],
 ['Backend and API testing','pytest, FastAPI TestClient/httpx, Postman/Newman','Run unit, integration, contract and repeatable negative API tests.'],
 ['Frontend and end-to-end testing','Vitest, React Testing Library and Playwright','Test React components and the complete shopping, approval and payment journey.'],
 ['Performance testing','Locust','Measure response time and reliability at the target of 25 concurrent demo users.'],
 ['Security testing','OWASP ZAP plus altered, expired and duplicate evidence fixtures','Scan web/API surfaces and verify rejection of unauthorized or tampered transactions.'],
 ['Data and operational diagnostics','psql/pgAdmin, structured logs and the Choreo console','Inspect PostgreSQL state, trace transactions and diagnose deployment or service failures.'],
]
tools_data=[]
for row_index,row in enumerate(tools_rows):
    style=styles['compact_head'] if row_index==0 else styles['compact']
    tools_data.append([Paragraph(value,style) for value in row])
tools_table=Table(tools_data,colWidths=[36*mm,59*mm,85*mm],hAlign='CENTER',repeatRows=1)
tools_table.setStyle(TableStyle([
 ('GRID',(0,0),(-1,-1),0.45,colors.HexColor('#BFC3C7')),
 ('BACKGROUND',(0,0),(-1,0),colors.HexColor('#E9EDF1')),
 ('VALIGN',(0,0),(-1,-1),'MIDDLE'),
 ('LEFTPADDING',(0,0),(-1,-1),4),('RIGHTPADDING',(0,0),(-1,-1),4),
 ('TOPPADDING',(0,0),(-1,-1),3),('BOTTOMPADDING',(0,0),(-1,-1),3),
]))
story.append(KeepTogether([
 Paragraph('5.3 Development and Testing Tools',styles['sub']),
 Paragraph('Table 3 Development and testing tools',styles['cap']),
 tools_table,
]))
gap(5)
sub('5.4 Evaluation and Feasibility')
p('Acceptance requires an approved purchase with evidence for every critical transition. Tests reject invalid or altered evidence, unauthorized access, insufficient funds and duplicate execution. Targets are 95% of non-LLM API requests within 2 seconds at 25 concurrent users, 75% coverage of critical backend logic, and restoration within 10 minutes. Usability checks cover consent, keyboard access and clear errors.')
p('Mock assets, pinned versions and early interface tests limit complexity. Docker Compose reduces risk if Choreo access is delayed. Appendices B and C define the complete functional and non-functional requirements.')
h('6 Resource Requirements')
p('Resources include computers with 8 GB RAM minimum (16 GB recommended), Windows or Linux, internet, Git, PostgreSQL, Docker and the selected frameworks. WSO2 will provide Choreo tools and platform access. The team will maintain code, mock data and container configurations for local Docker Compose operation. LLM access requires availability and cost confirmation.')

# Body page 3.
h('7 Work Distribution')
p('Table 4 assigns each member 20% of team effort. Every owner develops the component UI, APIs, database schema, tests, documentation and integrations.')
p('Table 4 Individual component ownership and responsibilities','cap')
work_rows=[
 ['<b>Member and index number</b>','<b>Component and assigned work</b>'],
 ['Jayalath J.H.P.H.K.<br/>[REDACTED:student-id]','<b>Conversational Shopping Agent</b><br/>Chat and progress UI; intent and session records; orchestration and streaming; Merchant, Wallet and Audit integration.'],
 ['Dahamsa WKMS<br/>[REDACTED:student-id]','<b>Merchant and Cart</b><br/>Catalogue, cart and admin UI; search, pricing, inventory and checkout APIs; orders and payment-result validation.'],
 ['Seneviratne MVTP<br/>[REDACTED:student-id]','<b>Secure Wallet and AP2 Mandates</b><br/>Approval UI and records; mandates, signing, verification and access controls; Merchant and Bank integration.'],
 ['Udeshika P S<br/>[REDACTED:student-id]','<b>Audit, Transaction and Monitoring</b><br/>Audit dashboard; event collection, correlation, search and reporting; append-only records; integration with all components.'],
 ['Kamburawala K.K.D.S.V.<br/>[REDACTED:student-id]','<b>Mock Bank and Payment</b><br/>Account and payment UI; balance, limits, authorization and idempotency; ledger and receipts; Wallet and Merchant integration.'],
]
work_data=[]
for row_index,row in enumerate(work_rows):
    style=styles['work_head'] if row_index==0 else styles['work']
    work_data.append([Paragraph(value,style) for value in row])
work_table=Table(work_data,colWidths=[57*mm,123*mm],hAlign='CENTER',repeatRows=1)
work_table.setStyle(TableStyle([
 ('GRID',(0,0),(-1,-1),0.45,colors.HexColor('#BFC3C7')),
 ('BACKGROUND',(0,0),(-1,0),colors.HexColor('#E9EDF1')),
 ('VALIGN',(0,0),(-1,-1),'MIDDLE'),
 ('LEFTPADDING',(0,0),(-1,-1),5),('RIGHTPADDING',(0,0),(-1,-1),5),
 ('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5),
]))
story.append(work_table)
gap(6)
p('All members share requirements, reviews, CI/CD, deployment, end-to-end testing and presentations, and provide component Dockerfiles, health checks and audit events. Each member allocates 55% to development, 15% to integration, 15% to testing, 10% to documentation and deployment, and 5% to reviews and presentations. Issues, commits and meeting records track contributions.')
h('8 References')
refs=[
 '[1] A2A Protocol Working Group. <i>Agent2Agent Protocol Specification.</i><br/><link href="https://a2a-protocol.org/latest/specification/">https://a2a-protocol.org/latest/specification/</link>',
 '[2] Docker. <i>Docker Compose Documentation.</i><br/><link href="https://docs.docker.com/compose/">https://docs.docker.com/compose/</link>',
 '[3] Google Agentic Commerce. <i>Agentic Payment Protocol Specification, v0.2.</i><br/><link href="https://github.com/google-agentic-commerce/AP2/blob/main/docs/ap2/specification.md">https://github.com/google-agentic-commerce/AP2/<br/>blob/main/docs/ap2/specification.md</link>',
 '[4] Model Context Protocol. <i>Specification.</i><br/><link href="https://modelcontextprotocol.io/specification/">https://modelcontextprotocol.io/specification/</link>',
 '[5] WSO2. <i>Choreo Product Brief.</i><br/><link href="https://wso2.com/files/Choreo-Product-Brief.pdf">https://wso2.com/files/Choreo-Product-Brief.pdf</link>',
 '[6] Google Agentic Commerce. <i>AP2 Samples and Demos.</i><br/><link href="https://github.com/google-agentic-commerce/AP2">https://github.com/google-agentic-commerce/AP2</link>',
 '[7] OpenAI. <i>Instant Checkout and the Agentic Commerce Protocol.</i><br/><link href="https://openai.com/index/buy-it-in-chatgpt/">https://openai.com/index/buy-it-in-chatgpt/</link>',
 '[8] x402 Foundation. <i>x402 Protocol Specification, v2.</i><br/><link href="https://github.com/x402-foundation/x402/blob/main/specs/x402-specification-v2.md">https://github.com/x402-foundation/x402/blob/main/specs/<br/>x402-specification-v2.md</link>',
]
for ref in refs: p(ref,'ref')
br()

# Body page 4. Faculty dates are tentative; intervening windows are proposed.
h('Appendix A: Plan of Action and Timeline')
p('Table 5 presents the proposed work as a Gantt chart from August 2026 to March 2027. Blue cells show active work periods. The exact Faculty deadlines are listed in Table 6 and remain tentative.')
p('Table 5 Project Gantt chart','cap')
months=['Aug','Sep','Oct','Nov','Dec','Jan','Feb','Mar']
gantt_rows=[
 ('Proposal and requirements', [1,0,0,0,0,0,0,0]),
 ('Architecture and system design', [0,1,1,0,0,0,0,0]),
 ('Component development', [0,0,1,1,0,0,0,0]),
 ('Integration, CI/CD and Choreo deployment', [0,0,0,1,1,0,0,0]),
 ('Testing, review fixes and evaluation', [0,0,0,0,1,1,0,0]),
 ('Reports, feedback and documentation', [0,0,0,0,0,1,1,0]),
 ('Final checks and presentation', [0,0,0,0,0,0,1,1]),
]
gantt_data=[[Paragraph('<b>Activity</b>',styles['gantt']), *[Paragraph(f'<b>{m}</b>',styles['gantt_head']) for m in months]]]
for activity, active in gantt_rows:
    gantt_data.append([Paragraph(activity,styles['gantt'])] + [Paragraph('',styles['gantt']) for _ in active])
gantt=Table(gantt_data,colWidths=[76*mm]+[13*mm]*8,hAlign='CENTER')
gantt_cmds=[
 ('GRID',(0,0),(-1,-1),0.45,colors.HexColor('#BFC3C7')),
 ('BACKGROUND',(0,0),(-1,0),colors.HexColor('#E9EDF1')),
 ('VALIGN',(0,0),(-1,-1),'MIDDLE'),
 ('ALIGN',(1,0),(-1,-1),'CENTER'),
 ('LEFTPADDING',(0,0),(-1,-1),5),('RIGHTPADDING',(0,0),(-1,-1),5),
 ('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6),
]
for row_index, (_activity, active) in enumerate(gantt_rows, start=1):
    for month_index, enabled in enumerate(active, start=1):
        if enabled:
            gantt_cmds.append(('BACKGROUND',(month_index,row_index),(month_index,row_index),colors.HexColor('#4F81BD')))
gantt.setStyle(TableStyle(gantt_cmds))
story.append(gantt)
gap(8)
p('Table 6 Faculty milestones','cap')
milestones=[
 ('3 Aug 2026','Draft Project Proposal submission'),
 ('31 Aug 2026','Revised Project Proposal submission'),
 ('19 Oct 2026','Interim Report submission and Presentation; entire system design evaluated; 10% of final marks'),
 ('21 Dec 2026','Codebase submission for code review; 15% of final marks'),
 ('15 Feb 2027','Draft Final Report submission'),
 ('20 Feb 2027','Company feedback form and Supervisor Meeting record book submission'),
 ('1 Mar 2027','Final Report submission and Presentation'),
]
milestone_data=[[Paragraph('<b>Date</b>',styles['milestone']),Paragraph('<b>Deliverable</b>',styles['milestone'])]]
milestone_data += [[Paragraph(date,styles['milestone']),Paragraph(item,styles['milestone'])] for date,item in milestones]
mt=Table(milestone_data,colWidths=[35*mm,145*mm],hAlign='CENTER',repeatRows=1)
mt.setStyle(TableStyle([
 ('GRID',(0,0),(-1,-1),0.45,colors.HexColor('#BFC3C7')),
 ('BACKGROUND',(0,0),(-1,0),colors.HexColor('#E9EDF1')),
 ('VALIGN',(0,0),(-1,-1),'MIDDLE'),
 ('LEFTPADDING',(0,0),(-1,-1),6),('RIGHTPADDING',(0,0),(-1,-1),6),
 ('TOPPADDING',(0,0),(-1,-1),4),('BOTTOMPADDING',(0,0),(-1,-1),4),
]))
story.append(mt)
gap(7)
p('All members share these milestones. Reviews continue throughout development, with February reserved for final corrections. Stretch features require baseline acceptance and must not delay submission.')

br()
h('Functional Requirements (Appendix B)')
p('Table 7 Functional requirements','cap')
functional_requirements=[
 ('FR-01','Mock identity and role access','The system shall provide mock user, merchant, wallet, bank and administrator identities with role-appropriate access.'),
 ('FR-02','Conversational request capture','The Shopping Agent shall accept a natural-language shopping request and store the original intent and constraints.'),
 ('FR-03','Agent response streaming','The Shopping Agent shall stream responses and display request, checkout and payment progress.'),
 ('FR-04','Product discovery','The Merchant service shall search the catalogue and return matching products with merchant, price and availability data.'),
 ('FR-05','Price and inventory validation','The Merchant service shall validate current price and available inventory before creating or approving checkout.'),
 ('FR-06','Cart and checkout creation','The Merchant service shall create a checkout containing item, quantity, price, merchant, total, expiry and status.'),
 ('FR-07','Trusted purchase review','The Wallet shall display the exact checkout, payment amount, merchant, expiry and constraints before requesting approval.'),
 ('FR-08','Checkout evidence','The system shall bind the approved merchant checkout to a verifiable Checkout Mandate or equivalent AP2 checkout evidence.'),
 ('FR-09','Payment mandate','The Wallet shall create and sign payment evidence bound to the approved checkout and selected mock credential.'),
 ('FR-10','Mandate verification','Receiving components shall verify schema version, signature, expiry, checkout binding, participant identity and applicable constraints.'),
 ('FR-11','Payment execution','The Mock Bank shall check mock account status, balance, limits and duplicate identifiers before authorizing or declining payment.'),
 ('FR-12','Ledger and receipts','The Mock Bank shall record the decision and ledger entry and return a receipt or structured rejection result.'),
 ('FR-13','Order completion','The Merchant shall update order and inventory state only after receiving a valid payment result.'),
 ('FR-14','Audit event collection','Every component shall emit structured events containing trace, transaction, actor, action, timestamp and outcome data.'),
 ('FR-15','Audit and monitoring dashboard','The Audit service shall provide searchable transaction timelines, verification results, errors and component health information.'),
 ('FR-16','Failure-safe rejection','The system shall reject expired evidence, altered checkout data, invalid signatures, insufficient funds, duplicate execution and unauthorized access.'),
 ('FR-17','Administrative demo controls','Authorized team members shall be able to reset mock data, inspect service status and prepare reproducible demonstration scenarios.'),
]
fr_data=[[Paragraph('<b>ID</b>',styles['req_head']),Paragraph('<b>Requirement</b>',styles['req_head']),Paragraph('<b>Description</b>',styles['req_head'])]]
fr_data += [[Paragraph(a,styles['req']),Paragraph(b,styles['req']),Paragraph(c,styles['req'])] for a,b,c in functional_requirements]
fr_table=Table(fr_data,colWidths=[18*mm,52*mm,110*mm],hAlign='CENTER',repeatRows=1)
fr_table.setStyle(TableStyle([
 ('GRID',(0,0),(-1,-1),0.45,colors.HexColor('#BFC3C7')),
 ('BACKGROUND',(0,0),(-1,0),colors.HexColor('#E9EDF1')),
 ('VALIGN',(0,0),(-1,-1),'MIDDLE'),
 ('ALIGN',(0,0),(0,-1),'CENTER'),
 ('LEFTPADDING',(0,0),(-1,-1),5),('RIGHTPADDING',(0,0),(-1,-1),5),
 ('TOPPADDING',(0,0),(-1,-1),4),('BOTTOMPADDING',(0,0),(-1,-1),4),
]))
story.append(fr_table)

br()
h('Non-Functional Requirements (Appendix C)')
p('Table 8 Non-functional requirements','cap')
non_functional_requirements=[
 ('NFR-01','Security','All deployed communication shall use TLS; secrets shall not be stored in source control; authorization shall follow least privilege.'),
 ('NFR-02','Deterministic controls','Price, inventory, mandate, signature, expiry, balance and payment-state decisions shall be executed by deterministic application code, not solely by an LLM.'),
 ('NFR-03','Auditability','Every critical state transition shall produce an immutable or append-only audit event linked by trace and transaction identifiers.'),
 ('NFR-04','Performance','At 25 concurrent demo users, at least 95% of non-LLM API requests should complete within 2 seconds in the test environment.'),
 ('NFR-05','Reliability and idempotency','A repeated payment request with the same idempotency key shall not create a second ledger entry or duplicate order completion.'),
 ('NFR-06','Data integrity','Database transactions and constraints shall prevent negative balances, invalid state transitions and inventory reduction without confirmed payment.'),
 ('NFR-07','Recoverability','Choreo shall provide health-checked managed deployment; the documented Docker Compose fallback shall restore the complete demo environment within 10 minutes.'),
 ('NFR-08','Usability and accessibility','The human-present flow shall clearly show item, merchant, price, expiry, constraints and decision status, with keyboard-accessible controls and readable errors.'),
 ('NFR-09','Maintainability','Components shall use documented interfaces, modular code, code review and automated tests. Critical backend logic should target at least 75% statement coverage.'),
 ('NFR-10','Portability','The application shall deploy on WSO2 Choreo and run locally through Docker Compose on supported Windows or Linux development machines.'),
 ('NFR-11','Interoperability','Inter-component payloads shall follow versioned JSON schemas and documented REST, A2A or MCP interaction patterns.'),
 ('NFR-12','Privacy','Only mock data shall be used; components shall minimize disclosures and shall not place credentials, private keys or complete tokens in logs.'),
 ('NFR-13','Observability','Every request shall carry a trace ID, and the system shall expose structured logs, service health and transaction status sufficient to diagnose end-to-end failures.'),
]
nfr_data=[[Paragraph('<b>ID</b>',styles['req_head']),Paragraph('<b>Quality</b>',styles['req_head']),Paragraph('<b>Measurable requirement</b>',styles['req_head'])]]
nfr_data += [[Paragraph(a,styles['req']),Paragraph(b,styles['req']),Paragraph(c,styles['req'])] for a,b,c in non_functional_requirements]
nfr_table=Table(nfr_data,colWidths=[20*mm,48*mm,112*mm],hAlign='CENTER',repeatRows=1)
nfr_table.setStyle(TableStyle([
 ('GRID',(0,0),(-1,-1),0.45,colors.HexColor('#BFC3C7')),
 ('BACKGROUND',(0,0),(-1,0),colors.HexColor('#E9EDF1')),
 ('VALIGN',(0,0),(-1,-1),'MIDDLE'),
 ('ALIGN',(0,0),(0,-1),'CENTER'),
 ('LEFTPADDING',(0,0),(-1,-1),5),('RIGHTPADDING',(0,0),(-1,-1),5),
 ('TOPPADDING',(0,0),(-1,-1),4),('BOTTOMPADDING',(0,0),(-1,-1),4),
]))
story.append(nfr_table)

def footer(canvas,doc):
    canvas.saveState()
    page=doc.page
    if page==3: label='i'
    elif page>=4: label=str(page-3)
    else: label=None
    if label:
        canvas.setFont('TNR',12)
        canvas.drawCentredString(W/2,4*mm,label)
    canvas.restoreState()

doc=SimpleDocTemplate(str(OUT),pagesize=A4,leftMargin=20*mm,rightMargin=10*mm,topMargin=10*mm,bottomMargin=10*mm,
 title='AgentPay - Nexus Final Project Proposal',author='AgentOps Group 30',subject='IN 2901 Software Development Project proposal and timeline')
# Remove implicit frame padding so the specified margins remain exact.
from reportlab.platypus import BaseDocTemplate, PageTemplate, Frame
doc=BaseDocTemplate(str(OUT),pagesize=A4,leftMargin=20*mm,rightMargin=10*mm,topMargin=10*mm,bottomMargin=10*mm,
 title='AgentPay - Nexus Final Project Proposal',author='AgentOps Group 30',subject='IN 2901 Software Development Project proposal and timeline')
doc.addPageTemplates(PageTemplate(id='all',frames=[Frame(20*mm,10*mm,CW,H-20*mm,leftPadding=0,rightPadding=0,topPadding=0,bottomPadding=0)],onPage=footer))
doc.build(story)
print(OUT)
