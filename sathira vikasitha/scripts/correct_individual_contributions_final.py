"""Targeted XML edits only. Never invoke the original 25-diagram generator."""
from pathlib import Path
import base64,copy,hashlib,html,json,re,shutil,subprocess,time,urllib.parse,zlib
import xml.etree.ElementTree as E

ROOT=Path(__file__).resolve().parents[1]
OLD=ROOT/'output/individual_contributions'
OUT=ROOT/'output/individual_contributions_final'
QA=ROOT/'tmp/individual_contributions_final'
DRAWIO=ROOT/'tmp/tools/drawio/app/draw.io.exe'
POPPLER=Path(r'C:\Users\USER\.cache\codex-runtimes\codex-primary-runtime\dependencies\native\poppler\Library\bin\pdftoppm.exe')
FOLDERS=sorted(p.name for p in OLD.iterdir() if p.is_dir())
CHANGES={}

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def plain(s):return html.unescape(re.sub('<[^>]*>',' ',s or '')).strip()

class Edit:
    def __init__(self,p):
        self.path=Path(p);self.tree=E.parse(p);self.top=self.tree.getroot();self.page=self.top.find('diagram')
        self.model=self.page.find('mxGraphModel')
        if self.model is None:
            self.model=E.fromstring(urllib.parse.unquote(zlib.decompress(base64.b64decode(self.page.text),-15).decode()))
            self.page.text=None;self.page.append(self.model)
        self.root=self.model.find('root');self.cells={c.get('id'):c for c in self.model.iter('mxCell') if c.get('id')}
        self.changes=[];self.n=0
    def set(self,id,value,why):
        c=self.cells[id];old=c.get('value','')
        if old==value:return
        c.set('value',value);self.changes.append({'cell':id,'before':plain(old),'after':plain(value),'reason':why})
    def replace(self,id,old,new,why):
        assert old in self.cells[id].get('value',''),(self.path,id,old)
        self.set(id,self.cells[id].get('value').replace(old,new),why)
    def style(self,id,**props):
        c=self.cells[id];c.set('style',c.get('style','')+''.join(f'{k}={v};' for k,v in props.items()))
    def geom(self,id):return self.cells[id].find('mxGeometry')
    def add_vertex(self,id,value,x,y,w,h,style=''):
        assert id not in self.cells
        c=E.SubElement(self.root,'mxCell',id=id,value=value,vertex='1',parent='1',style='html=1;whiteSpace=wrap;fontFamily=Arial;fontSize=14;fontColor=#243247;strokeColor=#607085;fillColor=#ffffff;spacing=8;'+style)
        E.SubElement(c,'mxGeometry',x=str(x),y=str(y),width=str(w),height=str(h),**{'as':'geometry'});self.cells[id]=c;return c
    def add_edge(self,id,a=None,b=None,label='',style='',start=None,end=None,points=None):
        c=E.SubElement(self.root,'mxCell',id=id,value=html.escape(label),edge='1',parent='1',style='html=1;edgeStyle=orthogonalEdgeStyle;rounded=0;fontFamily=Arial;fontSize=13;labelBackgroundColor=#ffffff;strokeColor=#243247;strokeWidth=1.4;endArrow=block;endFill=1;'+style)
        if a:c.set('source',a)
        if b:c.set('target',b)
        g=E.SubElement(c,'mxGeometry',relative='1',**{'as':'geometry'})
        for k,p in [('sourcePoint',start),('targetPoint',end)]:
            if p:E.SubElement(g,'mxPoint',x=str(p[0]),y=str(p[1]),**{'as':k})
        if points:
            arr=E.SubElement(g,'Array',**{'as':'points'})
            for x,y in points:E.SubElement(arr,'mxPoint',x=str(x),y=str(y))
        self.cells[id]=c;return c
    def text(self,id,text,x,y,w,h=35):
        return self.add_vertex(id,html.escape(text).replace('\n','<br>'),x,y,w,h,'text;strokeColor=none;fillColor=none;align=center;verticalAlign=middle;spacing=0;fontSize=12;')
    def seq_message(self,id,a,b,y,label,ret=False,selfcall=False):
        # Horizontal self-call labels stay above the loop rather than on its vertical segment.
        if selfcall:
            self.add_edge(id,start=(a+6,y),end=(a+6,y+40),points=[(a+105,y),(a+105,y+40)])
            self.text(id+'_label',label,a-135,y-48,300,44)
            self.add_vertex(id+'_exec','',a-6,y-8,12,56,'fillColor=#eef3f8;')
        else:
            self.add_edge(id,start=(a,y),end=(b,y),style='edgeStyle=none;'+('dashed=1;endArrow=open;endFill=0;' if ret else ''))
            self.text(id+'_label',label,min(a,b)+8,y-44,abs(a-b)-16,39)
            if not ret:self.add_vertex(id+'_exec','',b-6,y-8,12,28,'fillColor=#eef3f8;')
    def frame(self,id,x,y,w,h,guard):
        c=self.add_vertex(id,'',x,y,w,h,'rounded=0;fillColor=none;strokeWidth=1.4;')
        self.root.remove(c);self.root.insert(2,c)
        self.add_vertex(id+'_alt','alt',x,y,62,30,'shape=umlFrame;fillColor=#eef3f8;fontStyle=1;align=left;')
        self.text(id+'_guard',guard,x+80,y+4,w-100,27)
        self.style(id+'_guard',align='left',fontStyle='1',fontSize='13')
    def divider(self,id,x1,x2,y,guard):
        self.add_edge(id,start=(x1,y),end=(x2,y),style='edgeStyle=none;endArrow=none;dashed=1;')
        self.text(id+'_guard',guard,x1+20,y+8,x2-x1-40,28)
        self.style(id+'_guard',align='left',fontStyle='1',fontSize='13')
    def gap(self,cut,delta):
        # Shift absolute vertices/edge points; grow frames, lanes and execution bars spanning the inserted rows.
        for c in list(self.root):
            if c.tag!='mxCell':continue
            g=c.find('mxGeometry')
            if g is None:continue
            if c.get('vertex')=='1' and g.get('relative')!='1':
                y=float(g.get('y','0'));h=float(g.get('height','0'))
                if y>=cut:g.set('y',str(y+delta))
                elif y+h>cut:g.set('height',str(h+delta))
            if c.get('edge')=='1':
                for p in g.iter('mxPoint'):
                    if p.get('as')=='offset':continue
                    if p.get('y') is not None and float(p.get('y'))>=cut:p.set('y',str(float(p.get('y'))+delta))
        for a in ['pageHeight','dy']:
            if self.model.get(a):self.model.set(a,str(float(self.model.get(a))+delta))
    def note(self,text,why):
        candidates=[c for c in self.root if c.get('vertex')=='1' and 'shape=note;' in c.get('style','')]
        assert len(candidates)==1,self.path
        self.set(candidates[0].get('id'),html.escape(text).replace('\n','<br>'),why)
    def save(self):
        E.indent(self.top);self.tree.write(self.path,encoding='utf-8',xml_declaration=True)
        CHANGES[str(self.path.relative_to(OUT))]=self.changes

def begin():
    assert not OUT.exists(),'Final output already exists; refuse to overwrite it.'
    QA.mkdir(parents=True,exist_ok=True)
    originals={str(p):sha(p) for p in OLD.rglob('*') if p.is_file()}
    for p in [Path(r'C:\Users\USER\Desktop\30_AgentOps_Final Proposal.pdf'),Path(r'C:\Users\USER\Desktop\AgentPay_Nexus_Final_Use_Case_Corrected.drawio'),Path(r'C:\Users\USER\Desktop\AgentOps_ER_diagram.drawio'),ROOT/'output/diagrams/AgentOps_UML_Sequence_Diagram_Submission.drawio',ROOT/'output/diagrams/AgentOps_UML_Class_Diagram_Routed.drawio']:
        originals[str(p)]=sha(p)
    shutil.copytree(OLD,OUT)
    (QA/'original_hashes.json').write_text(json.dumps(originals,indent=2),encoding='utf-8')

def activity_action_before(ed,target,newid,label,lane):
    g=ed.geom(target);y=float(g.get('y'));x=40+lane*520+35
    incoming=[c for c in ed.root if c.get('edge')=='1' and c.get('target')==target]
    assert len(incoming)==1
    edge=incoming[0];source=edge.get('source');ed.gap(y-28,155)
    ed.add_vertex(newid,html.escape(label),x,y,260,70,'rounded=1;arcSize=16;align=center;')
    edge.set('target',newid)
    gg=edge.find('mxGeometry');arr=gg.find('Array')
    if arr is not None:gg.remove(arr)
    sg=ed.geom(source);sx=float(sg.get('x'))+float(sg.get('width'))/2
    arr=E.SubElement(gg,'Array',**{'as':'points'})
    for px,py in [(sx,y-28),(x+130,y-28)]:E.SubElement(arr,'mxPoint',x=str(px),y=str(py))
    tg=ed.geom(target);tx=float(tg.get('x'))+float(tg.get('width'))/2
    ed.add_edge(newid+'_next',newid,target,style='exitX=0.5;exitY=1;entryX=0.5;entryY=0;',points=[(x+130,y+127),(tx,y+127)])
    ed.changes.append({'cell':newid,'reason':'Show Merchant signing of approved CheckoutMandate after explicit approval, before payment evidence.'})

def activity_decision_before(ed,target,newid,question,fail_label,lane):
    g=ed.geom(target);y=float(g.get('y'));x=40+lane*520+35
    incoming=[c for c in ed.root if c.get('edge')=='1' and c.get('target')==target];assert len(incoming)==1
    edge=incoming[0];source=edge.get('source');ed.gap(y-28,155)
    ed.add_vertex(newid,html.escape(question),x+40,y,180,90,'rhombus;align=center;fontSize=13;spacing=5;')
    ed.add_vertex(newid+'_fail',html.escape(fail_label),x+315,y,155,80,'rounded=1;arcSize=16;align=center;fontSize=12;spacing=7;')
    ed.add_edge(newid+'_bad',newid,newid+'_fail','[invalid / changed]','exitX=1;exitY=0.5;entryX=0;entryY=0.5;')
    ed.add_vertex(newid+'_end','',x+378,y+90,28,28,'ellipse;fillColor=#ffffff;strokeColor=#243247;strokeWidth=2;')
    ed.add_vertex(newid+'_dot','',x+384,y+96,16,16,'ellipse;fillColor=#243247;strokeColor=#243247;')
    ed.add_edge(newid+'_end_edge',newid+'_fail',newid+'_end',style='exitX=0.5;exitY=1;entryX=0.5;entryY=0;')
    edge.set('target',newid);gg=edge.find('mxGeometry');arr=gg.find('Array')
    if arr is not None:gg.remove(arr)
    sg=ed.geom(source);sx=float(sg.get('x'))+float(sg.get('width'))/2
    arr=E.SubElement(gg,'Array',**{'as':'points'})
    for px,py in [(sx,y-28),(x+130,y-28)]:E.SubElement(arr,'mxPoint',x=str(px),y=str(py))
    ed.add_edge(newid+'_good',newid,target,'[valid and approved]','exitX=0.5;exitY=1;entryX=0.5;entryY=0;')
    ed.changes.append({'cell':newid,'reason':'Wallet must verify the approved CheckoutMandate returned by Merchant before signing PaymentMandate.'})

def individuals():
    p=lambda i,stem:OUT/FOLDERS[i]/(stem+'.drawio')
    d=Edit(p(0,'01_Use_Case'))
    d.set('n24','Request Wallet handoff<br>for selected checkout','Remove Wallet-owned trusted review from Shopping Agent scope.')
    d.set('n25','Forward checkout and<br>merchant-signed evidence','Shopping Agent orchestrates handoff; Wallet alone presents consent UI.')
    d.note('Shopping Agent records intent, queries Merchant, forwards checkout evidence to Wallet and streams outcomes.\nWallet independently displays exact terms and obtains explicit approval/rejection; the Agent cannot approve or sign for the shopper.\nRepeated actor symbols denote the same actor. FR-02,03,04,07,14,16; NFR-02,03,08,11,12,13','Clarify component boundary and external Wallet actor.')
    d.save()

    # CART is optional in the original cardinality; its FK must therefore be nullable.
    d=Edit(p(1,'02_ER'));d.replace('n19','FK cart_id -&gt; CART [proposed]','FK cart_id -&gt; CART (nullable) [proposed]','Align optional CART end multiplicity with FK nullability.')
    d.note('Proposed single-product cart; CHECKOUT.cart_id is nullable for a direct Agent checkout. Attributes are a focused subset, not a full DDL schema.\nCHECKOUT.product_id references PRODUCT independently of CART; order/inventory commit only after valid success, once per transaction.\nPK/FK/UQ and min..max cardinalities are conceptual. Team approval is required for cart persistence, optional FK and one-item baseline.','Distinguish confirmed responsibilities from proposed storage and document omitted FK line.')
    d.save()

    d=Edit(p(1,'03_Activity'));activity_action_before(d,'n31','fix_approved_checkout','Revalidate exact terms; bind/sign approved CheckoutMandate',1)
    d.set('n31','Wallet: verify approved CheckoutMandate, sign payment mandate; Bank verifies and decides','Show Wallet and Bank responsibilities after Merchant evidence.')
    d.note('Invalid or changed terms require renewed Wallet approval. A valid approved CheckoutMandate gates PaymentMandate generation.\nDeclined/pending/invalid results leave the order incomplete; duplicate success returns the existing order without a stock change.\nMerchant revalidates terms before signing; downstream Wallet verification rejects changed evidence. Critical transitions emit redacted audit events.','Replace generic failure note: an idempotent existing-order result is not a failed attempt.')
    d.save()

    # Merchant sequence: expose the post-approval signing contract and its changed-terms exit.
    d=Edit(p(1,'04_Sequence'))
    # Insert a self-verification row before payment creation; keep the existing chronology and existing alt frames.
    g=d.geom('n41');y=float(g.get('y'))+48 # self label top = message y - 48
    d.gap(y-48,85)
    d.seq_message('fix_revalidate',510,510,y-5,'revalidate terms; sign approved CheckoutMandate only if unchanged',selfcall=True)
    # This operation belongs before the Merchant return, so relocate the inserted loop to that preceding free row.
    # Move signing row into a new gap immediately before the signed-checkout return, preserving later inserted verification space.
    for id in ['fix_revalidate','fix_revalidate_label','fix_revalidate_exec']:
        c=d.cells[id];d.root.remove(c);del d.cells[id]
    # The new row after the return is used for Wallet verification, which genuinely occurs there.
    d.seq_message('fix_wallet_verify',850,850,y-5,'verify approved CheckoutMandate; reject changed terms',selfcall=True)
    d.set('n36','bindApprovedCheckout(approval, exactCheckoutHash)','Bind exact approved terms at Merchant.')
    d.set('n38','approved CheckoutMandate OR freshReviewRequired','Merchant returns a mandate only after exact-term revalidation.')
    d.set('n41','verify success; createPaymentMandate(); signByWallet()','Guard payment creation on verified approved merchant evidence.')
    # Insert a nested fragment around the existing payment subflow, with an explicit no-payment alternative.
    top=float(d.geom('fix_wallet_verify_label').get('y'))+90
    d.gap(top,65)
    bottom=float(d.geom('n64').get('y'))-22
    d.gap(bottom,150)
    d.frame('fix_cm_frame',65,top,1590,bottom-top+145,'[approved CheckoutMandate verified; terms unchanged]')
    d.divider('fix_cm_else',65,1655,bottom,'[changed / invalid approved checkout evidence]')
    d.seq_message('fix_no_payment',850,170,bottom+90,'freshReviewRequired; no PaymentMandate or payment',ret=True)
    d.note('Merchant bindApprovedCheckout revalidates price/stock, expiry and exact approved terms before creating/signing CheckoutMandate.\nWallet verifies the returned approved mandate before PaymentMandate generation; changed terms require renewed approval.\nOther result/replay branches are preserved. Message names remain conceptual contracts, not confirmed internal APIs.','State the signing precondition and failure branch explicitly.')
    d.save()

    d=Edit(p(1,'05_Class'))
    d.set('n9','+ searchCatalogue(criteria): Product[]<br>+ createCheckout(item, qty): Checkout<br>+ bindApprovedCheckout(approval): CheckoutMandate<br>+ completeOrder(result): Order','Expose the proposed Merchant contract required by corrected sequences.')
    d.note('Proposed signatures. createCheckout returns merchant-signed checkout terms; bindApprovedCheckout requires explicit approval and unchanged valid terms.\nCheckoutMandate.signByMerchant is a Merchant responsibility; Wallet signs PaymentMandate. Result validation gates a single order/inventory commit.\nSolid line: association with multiplicities; dashed open arrow: dependency. Cart persistence and one-item selection require team approval.','Clarify evidence versus approved mandate, without adding unrelated classes.')
    d.save()

    d=Edit(p(2,'01_Use_Case'))
    d.set('n18','Obtain approved CheckoutMandate;<br>create/sign PaymentMandate','Separate Merchant and Wallet signing ownership.')
    d.set('n23','Merchant / Shopping Agent','These components supply merchant evidence for Wallet verification; Bank verification remains external.')
    d.set('n24','Verify incoming checkout evidence','Wallet validates received merchant evidence rather than owning every receiving-service verifier.')
    d.note('Wallet owns trusted review and explicit approval/rejection. Merchant revalidates and signs approved CheckoutMandate after approval.\nWallet verifies that mandate before signing PaymentMandate. Merchant/Bank independently verify evidence they receive.\nRejected, expired or changed terms create no approved mandate/payment. Repeated symbols denote the same actor. FR-07,08,09,10,16.','Clarify external receiving-service verification and approval-dependent ownership.')
    d.save()

    d=Edit(p(2,'02_ER'))
    d.replace('n15','checkout_hash; signature_ref; expires_at','checkout_hash; schema_version; expires_at','SIGNATURE.mandate_id owns the signature relationship; remove redundant unqualified signature_ref.')
    d.replace('n19','wallet_id; amount; approved_at','wallet_id; amount; currency; approved_at','Preserve currency in bound payment evidence.')
    d.replace('n19','signature_ref; schema_version; expires_at','schema_version; expires_at','Use the shared mandate-signature relationship.')
    d.set('mult42','0..1','Each signature can reference this subtype only optionally; XOR selects exactly one mandate subtype.')
    d.set('mult45','0..1','Prevent two mandatory subtype parents for every SIGNATURE.')
    d.note('XOR: every SIGNATURE belongs to exactly one shared MANDATE, either CheckoutMandate OR PAYMENT_MANDATE, never both.\nAn approved CheckoutMandate requires an approved APPROVAL_REQUEST for the same checkout ID/hash. Rejected reviews have no mandate.\nShared metadata and proposed approval FK direction require team review. Keys/cardinalities are conceptual; no implemented tables are claimed.','Make exclusive signature parentage and approval binding explicit.')
    d.save()

    d=Edit(p(2,'03_Activity'))
    activity_decision_before(d,'n35','fix_verify_approved','Approved CheckoutMandate valid and unchanged?','Reject / request renewed review; no payment mandate',1)
    d.note('Review rejection/expiry ends without an approved mandate. Merchant signs only after approval and exact-term revalidation.\nWallet verifies the returned CheckoutMandate; changed terms require fresh review. Only then may Wallet sign PaymentMandate.\nReceiving-service verification can still reject payment evidence. Every critical outcome is audited with trace/transaction IDs when available.','Replace generic note with actual approval and verification outcomes.')
    d.save()

    d=Edit(p(2,'04_Sequence'))
    d.set('n42','revalidateTerms(); sign approved CheckoutMandate only if unchanged','Do not imply unconditional signing following revalidation.')
    cut=float(d.geom('n45').get('y'))-8;d.gap(cut,85)
    d.seq_message('fix_verify_approved_cm',510,510,cut+42,'verify approved CheckoutMandate: signature, expiry, identity, binding',selfcall=True)
    d.note('Pre-approval signedMerchantTerms are checkout evidence, not an approved CheckoutMandate. Merchant signing is approval-dependent.\nWallet verifies returned CheckoutMandate before PaymentMandate creation. Rejection/expiry/changed terms cannot authorize payment.\nProposed operation contracts; Merchant revalidation must return freshReviewRequired rather than signing changed terms.','Make the second verification explicit and keep the external Merchant boundary.')
    d.save()

    d=Edit(p(2,'05_Class'))
    d.note('All signatures/helpers are proposed. CheckoutMandate.signByMerchant requires explicit approval and unchanged, valid checkout terms.\nWallet obtains approval, verifies the approved CheckoutMandate, then creates/signs PaymentMandate. Rejected reviews create neither.\nSolid line: association with multiplicities; dashed open arrow: dependency. Approval persistence and FK direction require team review.','Document creation preconditions which associations alone cannot express.')
    d.save()

    d=Edit(p(3,'02_ER'))
    for id in ['mult36','mult37','mult39','mult40']:d.set(id,'','Projection arrows are derivations, not persistent ER associations with multiplicity.')
    d.note('AUDIT_EVENT is append-only; trace required, transaction/session refs nullable before allocation. FK references use only mock identities/data.\nDashed arrows denote read-only derivations, not FK relationships: EVENT_DETAILS and TIMELINE. SERVICE_STATUS is operational telemetry.\nThese views/storage choices and timeline query key need team approval; no extra tables or many-to-many association are confirmed.','Remove invented many-to-many semantics from derived timeline/details views.')
    d.save()

    d=Edit(p(4,'02_ER'))
    d.replace('n27','Projection of PAYMENT_TRANSACTION<br>Atomic key claim, no second transaction','Read-only PAYMENT_TRANSACTION view<br>Atomic key claim occurs in base storage','A read-only view cannot implement the atomic idempotency claim.')
    d.note('Conceptual single-debit ledger. Ledger.account_id must equal its transaction account; amounts/currency and receipt must match the decision.\nIdempotency reference is a read-only view: atomic unique-key claim and request-hash comparison occur in transactional base storage.\nTeam review: one-debit ledger, optional success receipt, request_hash and view persistence. Replays never create another ledger/order.','Clarify proposed persistence and integrity constraints without inventing a new subsystem.')
    d.save()

    # Component-specific Activity notes: collection/replay/denial are not all checkout failures.
    d=Edit(p(0,'03_Activity'))
    d.note('Unclear constraints request clarification; no matches returns a searchable outcome. A revised request starts another attempt.\nWallet owns review and explicit approval; Shopping Agent only hands off checkout evidence and streams returned status.\nMerchant price/stock and Wallet/Bank controls remain deterministic. Critical progress/outcome events carry trace and allocated transaction IDs.','Replace generic failure wording with Shopping outcomes and external responsibilities.')
    d.save()
    d=Edit(p(3,'03_Activity'))
    d.set('n7','Dashboard user','Authorization is checked later; do not presume every requester is already authorized.')
    d.set('n9','Emit redacted event: trace, transaction?, actor, action, time, outcome','Include the event timestamp and optional allocated transaction identifier.')
    d.note('Invalid event data is rejected before append. Valid events are immutable; correlation preserves trace and allocated transaction/session IDs.\nUnauthorized search is denied; it is not a checkout rejection. Dashboard reads do not alter audit history.\nHealth/search data is operational; redact secrets and complete credentials. FR-14,15; NFR-03,12,13.','Remove checkout/reapproval instructions from Audit workflow.')
    d.save()
    d=Edit(p(4,'03_Activity'))
    d.set('n11','Verify schema, signature, expiry, identity, checkout binding and constraints','Include applicable spending constraints from FR-10.')
    d.set('n44','Receive result; forward bound result to Merchant','Do not assign Merchant result validation to the Wallet swimlane.')
    d.note('Invalid evidence or account/funds/limit failure cannot debit. Same key/same payload returns prior outcome (pending if not final); conflict is rejected.\nA replay is an idempotent response, not a new failed payment. Declines create no ledger. Atomic success commits once.\nAll outcomes are audited; Merchant separately validates the bound successful result before one order/inventory update.','Remove generic renewed-approval note from replay/decline handling.')
    d.save()

def overall_copies():
    dest=OUT/'overall_review';dest.mkdir(exist_ok=True)
    src=Path(r'C:\Users\USER\Desktop\AgentPay_Nexus_Final_Use_Case_Corrected.drawio')
    shutil.copy2(src,dest/'Overall_Use_Case_Reference_Unchanged.drawio')
    # Modify a copy of the actual local submission sequence, keeping all original cells/messages and layout.
    src=ROOT/'output/diagrams/AgentOps_UML_Sequence_Diagram_Submission.drawio'
    path=dest/'Overall_Sequence_Approval_Corrected.drawio';shutil.copy2(src,path);d=Edit(path)
    for id,value in {
      'm9':'signMerchantCheckoutEvidence(terms)',
      'm11':'checkout + signedMerchantTerms',
      'm12':'reviewCheckout(checkout, signedMerchantTerms)',
      'm13':'verifyCheckoutEvidence(schema, signature, expiry, identity, binding)',
      'valid-guard':'[merchant checkout evidence valid]',
      'm14':'displayExactTerms(item, merchant, amount, expiry, constraints)',
      'm15':'approveOrReject(exactCheckoutHash)',
      'm16':'createPaymentMandate(approvedCheckoutMandate, approval, credentialRef)',
      'm26':'completeOrderIfValidSuccess(paymentResult)',
      'invalid-guard':'[merchant checkout evidence invalid, altered, or expired]',
      'm35':'checkoutEvidenceRejected(code, reason)'
    }.items():d.set(id,value,'Align local overall sequence with approval-dependent CheckoutMandate and the finalized Use Case.')
    d.gap(1340,600);d.gap(3280,520)
    d.geom('valid-guard').set('width','400');d.geom('invalid-guard').set('width','600')
    d.geom('payment-frame').set('x','95');d.geom('payment-frame').set('width','1420')
    d.geom('payment-alt').set('x','95');d.geom('approved-guard').set('x','175')
    d.geom('declined-guard').set('x','115')
    d.geom('payment-divider').find("mxPoint[@as='sourcePoint']").set('x','95')
    d.frame('fix_consent',75,1340,1460,2400,'[explicit approval received for exact unchanged terms]')
    d.seq_message('fix_record_approval',900,900,1388,'recordApproval(exactCheckoutHash)',selfcall=True)
    d.seq_message('fix_request_cm',900,650,1485,'bindApprovedCheckout(approval, exactCheckoutHash)')
    d.seq_message('fix_merchant_cm',650,650,1555,'revalidate terms; sign approved CheckoutMandate only if unchanged',selfcall=True)
    d.seq_message('fix_cm_return',650,900,1660,'approved CheckoutMandate OR freshReviewRequired',ret=True)
    d.seq_message('fix_wallet_cm_verify',900,900,1730,'verify approved CheckoutMandate: signature, expiry, binding',selfcall=True)
    d.frame('fix_cm_valid',85,1810,1440,1695,'[approved CheckoutMandate verified; exact terms unchanged]')
    d.divider('fix_cm_changed',85,1525,3320,'[changed / invalid approved checkout evidence]')
    d.seq_message('fix_renewed_review',900,400,3390,'freshReviewRequired; no PaymentMandate/payment',ret=True)
    d.seq_message('fix_changed_ui',400,160,3460,'show fresh review required',ret=True)
    d.divider('fix_consent_reject',75,1535,3550,'[rejected / approval expired]')
    d.seq_message('fix_consent_audit',900,1440,3620,'collectEvent(USER_REJECTED_OR_EXPIRED, traceId)')
    d.seq_message('fix_consent_ui',900,160,3690,'purchase not authorized; no approved mandates',ret=True)
    # Long existing self-call labels are made readable as horizontal labels, without changing their endpoints.
    for id in ['m2','m8','m9','m13','m16','m19','m20','m21','m22']:
        c=d.cells[id];g=c.find('mxGeometry');ps=g.findall('mxPoint');a=ps[0];x=float(a.get('x'));y=float(a.get('y'));label=c.get('value','')
        c.set('value','');d.text('label_'+id,label,x-130,y-47,300,44)
    d.text('fix_contract_note','Merchant validates exact approved terms before signing; Wallet verifies returned mandate before payment.\ncompleteOrderIfValidSuccess validates result authenticity/binding and duplicate completion before inventory mutation.\nConceptual contracts; delegated purchasing is outside baseline. Original local sequence preserved separately.',80,4130,1440,90)
    d.model.set('pageHeight','4260');d.model.set('dy','4260');d.save()

    src=ROOT/'output/diagrams/AgentOps_UML_Class_Diagram_Routed.drawio'
    path=dest/'Overall_Class_Approval_Corrected.drawio';shutil.copy2(src,path);d=Edit(path)
    d.set('m_checkout_evidence_1b','0..1','Checkout exists without an approved CheckoutMandate; every approved mandate still has exactly one checkout.')
    d.set('m_payment_mandate_1a','0..1','A PaymentMandate can exist before a bank transaction; do not require immediate execution.')
    d.set('e_agent_wallet','submits checkout for review','Shopping Agent forwards merchant evidence; it does not originate approved mandates.')
    d.text('fix_approval_contract','Creation contract: merchant-signed checkout terms may exist before consent. Approved CheckoutMandate is optional (0..1) until explicit approval and unchanged valid terms.\nMerchant creates/signs approved CheckoutMandate; Wallet verifies it and creates/signs PaymentMandate. Rejection/expiry creates neither.\nClass associations show structure, not temporal authorization. Existing methods remain conceptual; helper API names are not implementation claims.',150,1810,2280,110)
    d.model.set('pageHeight','1980');d.model.set('dy','1980');d.save()

def synchronize():
    for folder in FOLDERS:
        path=OUT/folder/'00_All_Five_Diagrams.drawio';t=E.parse(path);root=t.getroot()
        for stem in ['01_Use_Case','02_ER','03_Activity','04_Sequence','05_Class']:
            single=OUT/folder/(stem+'.drawio');key=str(single.relative_to(OUT))
            if key not in CHANGES:continue
            page=copy.deepcopy(E.parse(single).getroot().find('diagram'));old=next(p for p in root.findall('diagram') if p.get('name')==page.get('name'));idx=list(root).index(old);root.remove(old);root.insert(idx,page)
        E.indent(root);t.write(path,encoding='utf-8',xml_declaration=True)
    (QA/'change_log.json').write_text(json.dumps(CHANGES,indent=2),encoding='utf-8')
    print('Targeted changes:',len([p for p in CHANGES if not p.startswith('overall_review')]),'individual diagrams;',len([p for p in CHANGES if p.startswith('overall_review')]),'overall corrected copies.',flush=True)

def validate(p):
    t=E.parse(p);pages=t.getroot().findall('diagram')
    for page in pages:
        model=page.find('mxGraphModel');assert model is not None,p
        allids=[e.get('id') for e in model.iter() if e.get('id')];assert len(allids)==len(set(allids)),p
        for c in model.iter('mxCell'):
            for attr in ['source','target','parent']:
                if c.get(attr):assert c.get(attr) in allids,(p,c.get('id'),attr)
    return len(pages)

def export_one(p,pdf,allpages=False):
    from pypdf import PdfReader
    expected=5 if allpages else 1
    for attempt in range(3):
        args=[str(DRAWIO),'--disable-gpu','--export','--format','pdf','--crop','--output',str(pdf),str(p)]
        if allpages:args.insert(3,'--all-pages')
        try:subprocess.run(args,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=45)
        except subprocess.TimeoutExpired:print('Retry renderer:',p.name,flush=True)
        for _ in range(40):
            if pdf.exists() and pdf.stat().st_size>1000:break
            time.sleep(.1)
        if pdf.exists() and len(PdfReader(pdf).pages)==expected:return
    raise RuntimeError('Export failed: '+str(p))

def export_changed():
    changes=json.loads((QA/'change_log.json').read_text())
    for rel in changes:
        p=OUT/rel;validate(p);pdf=p.with_suffix('.pdf')
        if pdf.exists():pdf.unlink() # only the copied, changed derivative
        export_one(p,pdf)
        prefix=QA/(p.parent.name+'_'+p.stem)
        subprocess.run([str(POPPLER),'-singlefile','-scale-to','2200','-png',str(pdf),str(prefix)],check=True,capture_output=True)
        print('Rendered',rel,flush=True)
    for folder in FOLDERS:
        p=OUT/folder/'00_All_Five_Diagrams.drawio';assert validate(p)==5
        export_one(p,QA/(folder+'_combined.pdf'),True)
        print('Verified combined:',folder,flush=True)
    # Review sheets include changed and byte-identical passed diagrams.
    from PIL import Image,ImageDraw
    for folder in FOLDERS:
        sheet=Image.new('RGB',(3000,2100),'#dce3eb');draw=ImageDraw.Draw(sheet)
        for j,stem in enumerate(['01_Use_Case','02_ER','03_Activity','04_Sequence','05_Class']):
            p=QA/(folder+'_'+stem+'.png')
            if not p.exists():p=ROOT/'tmp/individual_contributions'/(folder+'_'+stem+'.png')
            im=Image.open(p).convert('RGB');im.thumbnail((970,970));x=j%3*1000+(1000-im.width)//2;y=j//3*1050+45
            sheet.paste(im,(x,y));draw.text((j%3*1000+20,j//3*1050+12),stem,fill='black')
        sheet.save(QA/(folder+'_review.png'))

if __name__=='__main__':
    import sys
    if 'export' in sys.argv:export_changed()
    else:begin();individuals();overall_copies();synchronize()
