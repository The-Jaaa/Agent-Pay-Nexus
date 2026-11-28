from pathlib import Path
from zipfile import ZipFile
from lxml import etree as E
import hashlib,json,re
ROOT=Path(r'C:/Users/USER/Documents/ChatGPT/proj')
SRC=ROOT/'output/AgentPay_Nexus_Chapter_1_Targeted_Review/AgentPay_Nexus_Interim_Report_Chapter_1_Review.docx'
OUT=ROOT/'output/AgentPay_Nexus_Interim_Report_Final_Writing_Pass'
OUT.mkdir(exist_ok=True)
DST=OUT/'AgentPay_Nexus_Interim_Report_Final.docx'
assert not DST.exists()
ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
with ZipFile(SRC) as z: raw=z.read('word/document.xml')
root=E.fromstring(raw); ps=root.find('w:body',ns).findall('w:p',ns)
def text(p):return ''.join(p.xpath('.//w:t/text()',namespaces=ns))
changes={
219:'Finding a product is only one part of a purchase: the system must also exchange checkout information, obtain consent, process payment and explain the result. This review examines how existing approaches address these tasks and what they contribute to AgentPay Nexus. The comparison helps determine which responsibilities belong to the Shopping Agent, Merchant, Wallet, Mock Bank and Audit components.',
236:'AgentPay Nexus needs five components to exchange information, verify evidence and update transaction state consistently. This chapter explains how the technologies selected in the proposal support those tasks. The HTML screens provide an initial reference for interface development; the selected frontend, services and database have not yet been integrated.',
250:'The proposal adopts iterative development so that the team can review interfaces and trust boundaries as the components are connected. This follows the Agile emphasis on frequent delivery and adaptation [3]. For AgentPay Nexus, the planned sequence starts with a valid purchase, followed by rejection and retry cases. Completed sprints or an established Scrum process are not documented at this stage.',
258:'In the proposed AgentPay Nexus journey, the Shopping Agent recommends products, the Wallet obtains approval and the Mock Bank executes the simulated payment. This chapter follows their interactions from the shopping request to the returned result, including rejection and repeated requests. The flow describes the intended design; an integrated service demonstration has not yet been completed.',
305:'The services need consistent identifiers to connect discovery, checkout, approval, payment and audit records to the same purchase. Payment evidence must remain bound to the approved checkout terms. Payloads and interfaces must distinguish pending and rejected outcomes. Before integration, the team still needs to agree payload versions and error responses.',
311:'The available interface work consists of eleven screens and their associated HTML, covering the five components and shared demonstration controls. The screens show navigation, role-specific information and sample outcomes, allowing the purchase journey to be reviewed before service integration. Appendix D presents monochrome screenshots with enlarged details.',
324:'The screens make Wallet approval visible and provide Bank decisions and Audit information for reviewing the proposed journey. They also include rejection states and administrative controls across the five component areas. This coverage supports design review, although no usability study or accessibility test has been completed.',
330:'The requirements, UML models and interface prototypes describe how AgentPay Nexus is intended to work. The payment and approval controls still need to be implemented and demonstrated together. This chapter reviews progress against the objectives, unresolved design issues, and the development and evaluation work that remains.',
339:'Evaluation will begin with deterministic unit and contract tests, followed by complete purchase journeys across the services. For an approved purchase, the evidence must show approval of the exact checkout terms, one payment execution and one completed order. Negative cases will cover altered or expired evidence, invalid signatures, unauthorized access, insufficient funds, key conflicts and repeated result delivery. Appendix E lists the initial scenarios and the records each test execution should retain.',
371:'The Merchant design covers discovery, cart selection, price and stock validation, checkout creation, and order completion after a validated successful payment. Its interface prototypes include the storefront and active cart, alongside inventory and order administration. These screens illustrate current prices, reserved stock, checkout expiry, a completed order and a controlled changed-price scenario.',
439:'Requirement: FR-11. Acceptance condition: A new key enters account checks; a matching replay returns its stored outcome; conflicting reuse is rejected without execution.',
454:'Requirement: FR-16. Acceptance condition: Attempts involving expired or altered evidence, unauthorized access or duplicate execution are rejected, and their outcomes are returned and audited.'}
# Remove one redundant cross-reference sentence repeated on every reserved UML page.
suffix=' Its concepts support the component responsibilities discussed in Chapter 5.'
for i in range(464,537):
 t=text(ps[i])
 if t.endswith(suffix): changes[i]=t[:-len(suffix)]
record=[]
for i,new in changes.items():
 p=ps[i];old=text(p);assert old and old!=new
 assert re.findall(r'\[\d+(?:, \d+)*\]',old)==re.findall(r'\[\d+(?:, \d+)*\]',new),(i,'citation changed')
 assert not p.xpath('.//w:fldChar|.//w:instrText|.//w:drawing',namespaces=ns)
 ts=p.xpath('.//w:t',namespaces=ns);ts[0].text=new
 for t in ts[1:]:t.text=''
 record.append({'paragraph':i,'before':old,'after':new})
newraw=E.tostring(root,xml_declaration=True,encoding='UTF-8',standalone=True)
with ZipFile(SRC) as src, ZipFile(DST,'w') as dst:
 for info in src.infolist():dst.writestr(info,newraw if info.filename=='word/document.xml' else src.read(info.filename))
# Prove every structural/formatting element and other ZIP part is unchanged.
a=E.fromstring(raw);b=E.fromstring(newraw)
for r in (a,b):
 for t in r.xpath('//w:t',namespaces=ns):t.text=''
assert E.tostring(a,method='c14n')==E.tostring(b,method='c14n')
with ZipFile(SRC) as a,ZipFile(DST) as b:
 for name in a.namelist():
  if name!='word/document.xml':assert a.read(name)==b.read(name),name
allold=' '.join(E.fromstring(raw).xpath('//w:t/text()',namespaces=ns));allnew=' '.join(root.xpath('//w:t/text()',namespaces=ns))
meta={'baseline':str(SRC),'output':str(DST),'changed_paragraphs':len(changes),'substantive_wording_edits':12,'redundant_UML_sentences_removed':len(changes)-12,'word_count_before':len(allold.split()),'word_count_after':len(allnew.split()),'original_sha256':hashlib.sha256(SRC.read_bytes()).hexdigest(),'formatting_and_other_parts':'unchanged'}
(OUT/'Revision_Record.json').write_text(json.dumps({'validation':meta,'changes':record},indent=2),encoding='utf8')
print(json.dumps(meta,indent=2))
