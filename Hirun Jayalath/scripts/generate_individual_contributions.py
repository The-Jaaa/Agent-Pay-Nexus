from __future__ import annotations
import copy, hashlib, html, json, re, subprocess, time, zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output'/'individual_contributions'
TMP=ROOT/'tmp'/'individual_contributions'
DRAWIO=ROOT/'tmp'/'tools'/'drawio'/'app'/'draw.io.exe'
POPPLER=Path(r'C:\Users\USER\.cache\codex-runtimes\codex-primary-runtime\dependencies\native\poppler\Library\bin\pdftoppm.exe')
INK='#243247'; PALE='#eef3f8'; LINE='#607085'
SOURCES=[Path(r'C:\Users\USER\Desktop\30_AgentOps_Final Proposal.pdf'),Path(r'C:\Users\USER\Downloads\AgentOps_Team_30_AP2_Draft_Proposal (1).pdf'),Path(r'C:\Users\USER\Desktop\AgentOps_ER_diagram.drawio'),Path(r'C:\Users\USER\Desktop\AgentPay_Nexus_Final_Use_Case_Corrected.drawio')]

class Diagram:
    def __init__(self,title,owner,kind,w=1480,h=1300):
        self.title=title; self.owner=owner; self.kind=kind; self.w=w; self.h=h
        self.page=ET.Element('diagram',name=kind)
        self.model=ET.SubElement(self.page,'mxGraphModel',dx=str(w),dy=str(h),grid='1',gridSize='10',page='1',pageScale='1',pageWidth=str(w),pageHeight=str(h),background='#ffffff',math='0',shadow='0')
        self.root=ET.SubElement(self.model,'root'); ET.SubElement(self.root,'mxCell',id='0'); ET.SubElement(self.root,'mxCell',id='1',parent='0')
        self.n=1; self.boxes={}
        self.text(f'AgentPay - Nexus | {kind}',40,25,w-80,35,22,True)
        self.text(f'{owner} | {title}',40,65,w-80,28,17,True)
        self.text('Proposed conceptual design | Final proposal Section 7 and Appendices B/C | Mock assets only',40,102,w-80,25,13)
    def vertex(self,value,x,y,w,h,style='',parent='1',track=True):
        self.n+=1; ident='n'+str(self.n)
        c=ET.SubElement(self.root,'mxCell',id=ident,value=value,vertex='1',parent=parent,style=f'html=1;whiteSpace=wrap;fontFamily=Arial;fontSize=14;fontColor={INK};strokeColor={LINE};fillColor=#ffffff;spacing=8;'+style)
        ET.SubElement(c,'mxGeometry',x=str(x),y=str(y),width=str(w),height=str(h),**{'as':'geometry'})
        if track:self.boxes[ident]=(x,y,w,h)
        return ident
    def text(self,value,x,y,w,h,size=14,bold=False,align='left'):
        return self.vertex(html.escape(value).replace('\n','<br>'),x,y,w,h,f'text;strokeColor=none;fillColor=none;fontSize={size};fontStyle={1 if bold else 0};align={align};verticalAlign=middle;spacing=0;',track=False)
    def edge(self,a=None,b=None,label='',style='',points=None,start=None,end=None):
        self.n+=1
        c=ET.SubElement(self.root,'mxCell',id='e'+str(self.n),value=html.escape(label),edge='1',parent='1',style=f'edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;endArrow=block;endFill=1;strokeWidth=1.4;strokeColor={INK};fontColor={INK};fontFamily=Arial;fontSize=13;labelBackgroundColor=#ffffff;'+style)
        if a:c.set('source',a)
        if b:c.set('target',b)
        g=ET.SubElement(c,'mxGeometry',relative='1',**{'as':'geometry'})
        if points:
            arr=ET.SubElement(g,'Array',**{'as':'points'})
            for x,y in points:ET.SubElement(arr,'mxPoint',x=str(x),y=str(y))
        for key,p in [('sourcePoint',start),('targetPoint',end)]:
            if p:ET.SubElement(g,'mxPoint',x=str(p[0]),y=str(p[1]),**{'as':key})
        return c
    def note(self,value,y):
        self.vertex(html.escape(value).replace('\n','<br>'),40,y,self.w-80,82,'shape=note;size=15;align=left;verticalAlign=middle;fillColor=#f7f9fc;fontSize=13;',track=False)
    def save(self,path):
        m=ET.Element('mxfile',host='app.diagrams.net',type='device',version='26.0.0');m.append(copy.deepcopy(self.page))
        ET.indent(m);ET.ElementTree(m).write(path,encoding='utf-8',xml_declaration=True)

MEMBERS=[
 ('01_Conversational_Shopping_Agent','Jayalath J.H.P.H.K. (244082X)','Conversational Shopping Agent','FR-02,03,04,07,14,16; NFR-02,03,08,11,12,13'),
 ('02_Merchant_and_Cart','Dahamsa WKMS (244039A)','Merchant and Cart','FR-04,05,06,08,10,13,14,16,17; NFR-02,05,06'),
 ('03_Secure_Wallet_and_AP2_Mandates','Seneviratne MVTP (244195V)','Secure Wallet and AP2 Mandates','FR-01,07,08,09,10,14,16; NFR-01,02,03,08,12'),
 ('04_Audit_Transaction_and_Monitoring','Udeshika P S (244211U)','Audit, Transaction and Monitoring','FR-14,15,17; NFR-01,03,07,12,13'),
 ('05_Mock_Bank_and_Payment','Kamburawala K.K.D.S.V. (244098C)','Mock Bank and Payment','FR-10,11,12,14,16; NFR-02,03,05,06,12'),
]

# Use-case row: initiating external actor, primary case, related case, relation, supporting external actor.
UC=[
 [ ('Shopper','Submit shopping request','Store original intent\nand constraints','include',None),('Shopper','Find products','Search Merchant catalogue','include','Merchant'),('Shopper','View request, checkout\nand payment progress','Stream status updates','include',None),('Shopper','Request trusted checkout review','Review exact terms and decide','include','Wallet') ],
 [ ('Shopping Agent','Discover products','Search catalogue','include',None),('Shopper','Manage cart selection','Validate current price and stock','include',None),('Shopping Agent','Create checkout','Validate current price and stock','include',None),('Mock Bank / Wallet','Handle payment result','Complete order and update inventory','extend [valid success]',None) ],
 [ ('Shopping Agent','Review checkout','Verify merchant terms','include',None),('Shopper','Decide purchase','Display exact terms and constraints','include',None),('Shopper','Decide purchase','Bind and sign approved mandates','extend [approved & valid]','Merchant'),('Merchant / Mock Bank','Verify received mandate','Verify schema, signature, expiry,\nidentity, binding and constraints','include',None) ],
 [ ('All source components','Receive audit event','Validate required fields','include',None),('All source components','Store valid audit event','Append immutable record','include',None),('Authorized team member','Search transaction timeline','Inspect verification and errors','extend [details requested]',None),('Authorized team member','Monitor component health','Read health status','include','Component health endpoints') ],
 [ ('Wallet','Process mock payment request','Verify payment evidence','include',None),('Wallet','Process verified new request','Check account, balance and limits','include',None),('Wallet','Handle repeated request','Return prior result without execution','include',None),('Wallet','Return payment decision','Issue success receipt','extend [authorized]','Merchant') ]
]
UC_NOTES=[
 'Merchant owns catalogue and checkout validation. Wallet owns consent and signing; Shopping Agent only orchestrates.\nRole access and structured audit emission apply throughout. Changed checkout terms require a fresh review.',
 'Order completion is conditional: validate successful result, checkout/amount/merchant binding and duplicate completion first.\nCatalogue/cart changes do not authorize payment. Authorized team members also maintain demo catalogue data (FR-17).',
 'A review may be rejected or expire. No approved CheckoutMandate or PaymentMandate is created on that path.\nMerchant signs checkout evidence; Wallet signs payment evidence after explicit consent. Verification is deterministic.',
 'Search results are read-only. There is no audit update/delete use case. Invalid events return a structured rejection.\nTrace IDs are required; transaction IDs are preserved whenever allocated. Never log secrets or complete credentials.',
 'Invalid evidence is rejected. New valid requests are authorized or declined deterministically.\nRepeated keys with the same payload return the existing result; key reuse with a changed payload is rejected.'
]
def use_case(i):
    _,owner,title,refs=MEMBERS[i];d=Diagram(title,owner,'Use Case',1580,1080)
    d.vertex(title,290,160,1000,730,'swimlane;startSize=40;horizontal=1;fontStyle=1;fontSize=17;fillColor=#ffffff;',track=False)
    for r,(actor,main,related,relation,support) in enumerate(UC[i]):
        y=230+r*165
        a=d.vertex(html.escape(actor).replace('\n','<br>'),75,y-5,135,95,'shape=umlActor;verticalLabelPosition=bottom;verticalAlign=top;align=center;spacingTop=5;',track=False)
        m=d.vertex(html.escape(main).replace('\n','<br>'),345,y,330,90,'ellipse;align=center;')
        n=d.vertex(html.escape(related).replace('\n','<br>'),880,y,350,90,'ellipse;align=center;')
        d.edge(a,m,style='endArrow=none;exitX=1;exitY=0.5;entryX=0;entryY=0.5;')
        if relation=='include':d.edge(m,n,'<<include>>','dashed=1;endArrow=open;exitX=1;exitY=0.5;entryX=0;entryY=0.5;')
        else:d.edge(n,m,'<<extend>>\n'+relation[7:],'dashed=1;endArrow=open;exitX=0;exitY=0.5;entryX=1;entryY=0.5;')
        if support:
            s=d.vertex(html.escape(support),1370,y-5,150,95,'shape=umlActor;verticalLabelPosition=bottom;verticalAlign=top;align=center;',track=False)
            d.edge(n,s,style='endArrow=none;exitX=1;exitY=0.5;entryX=0;entryY=0.5;')
    d.note(UC_NOTES[i]+'\nRepeated actor symbols denote the same actor. Requirements: '+refs,925)
    return d

# Entity records use the established source names. Split records are explicitly proposed.
ER=[
 [ ('USER [external]',['PK participant_id','display_name; status']),('SHOPPING_SESSION',['PK session_id','FK user_id -> USER','UQ trace_id; original_intent','constraints; status; started_at']),('REQUEST_RECORD [proposed]',['PK request_id','FK session_id -> SHOPPING_SESSION','request_text; captured_at']),('INTENT_CONSTRAINT [proposed]',['PK constraint_id','FK request_id -> REQUEST_RECORD','constraint_name; constraint_value']),('PROGRESS_UPDATE [proposed]',['PK progress_id','FK session_id -> SHOPPING_SESSION','status; occurred_at; trace_id']),('CHECKOUT [external]',['PK checkout_id','FK session_id -> SHOPPING_SESSION','transaction_id (correlation ref)','status; total_amount; expires_at']) ],
 [ ('PRODUCT',['PK product_id','FK merchant_id -> MERCHANT [external]','name; unit_price; currency; active']),('INVENTORY_RECORD',['PK,FK product_id -> PRODUCT','quantity_on_hand; updated_at']),('CART [proposed]',['PK cart_id','FK session_id -> SHOPPING_SESSION [external]','FK product_id -> PRODUCT (nullable)','quantity; status']),('CHECKOUT',['PK checkout_id','FK product_id -> PRODUCT','FK cart_id -> CART [proposed]','merchant_id; quantity; total_amount','unit_price_snapshot; currency; expires_at']),('ORDER',['PK order_id','FK,UQ checkout_id -> CHECKOUT','FK,UQ transaction_id -> PAYMENT_TRANSACTION','status; completed_at']),('PAYMENT_TRANSACTION [external]',['PK transaction_id','merchant_id; amount; currency','status; decision_reason']) ],
 [ ('CHECKOUT [external]',['PK checkout_id','merchant_id; total_amount; currency','checkout_hash [proposed]; expires_at']),('APPROVAL_REQUEST',['PK approval_id','FK checkout_id -> CHECKOUT [proposed]','FK wallet_id -> WALLET [external]','presented_summary; status','requested_at; decided_at']),('CheckoutMandate',['PK mandate_id','FK,UQ checkout_id -> CHECKOUT','FK,UQ approval_id -> APPROVAL_REQUEST [proposed]','checkout_hash; signature_ref; expires_at']),('PAYMENT_MANDATE',['PK mandate_id','FK,UQ checkout_mandate_id -> CheckoutMandate','FK credential_id -> MOCK_CREDENTIAL','wallet_id; amount; approved_at','signature_ref; schema_version; expires_at']),('MOCK_CREDENTIAL',['PK credential_id','FK wallet_id -> WALLET [external]','account_id [external ref]; credential_ref','credential_type; status']),('SIGNATURE',['PK signature_id','FK mandate_id -> MANDATE [shared metadata]','key_ref; algorithm; signature_value','signed_at']) ],
 [ ('SHOPPING_SESSION [external]',['PK session_id','UQ trace_id; status']),('AUDIT_EVENT',['PK event_id','trace_id (required correlation key)','FK session_id -> SHOPPING_SESSION (nullable)','FK transaction_id -> PAYMENT_TRANSACTION (nullable)','actor_id; action; occurred_at; outcome']),('PAYMENT_TRANSACTION [external]',['PK transaction_id','status; amount; decided_at']),('EVENT_DETAILS [proposed view]',['PK,FK event_id -> AUDIT_EVENT','verification / error details','Redacted JSON; stored in AUDIT_EVENT.details']),('SERVICE_STATUS [proposed view]',['PK component_id','status; checked_at','Health endpoint projection, not audit history']),('TIMELINE [proposed view]',['trace_id; transaction_id (nullable)','ordered event references','Derived from AUDIT_EVENT; no duplicate storage']) ],
 [ ('BANK_ACCOUNT',['PK account_id','FK user_id -> USER [external]','balance; daily_limit; per_txn_limit','currency; status']),('PAYMENT_TRANSACTION',['PK transaction_id','FK account_id -> BANK_ACCOUNT','FK,UQ payment_mandate_id [external]','UQ idempotency_key; request_hash [proposed]','amount; currency; status; decision_reason']),('LEDGER_ENTRY',['PK entry_id','FK account_id -> BANK_ACCOUNT','FK,UQ transaction_id -> PAYMENT_TRANSACTION','amount; balance_after; entry_type']),('RECEIPT',['PK receipt_id','FK,UQ transaction_id -> PAYMENT_TRANSACTION','UQ receipt_no; total_amount','issued_at; receipt_document']),('PAYMENT_MANDATE [external]',['PK mandate_id','checkout_mandate_id; amount; currency','credential_ref; signature; expires_at']),('IDEMPOTENCY_REFERENCE [proposed view]',['UQ idempotency_key','transaction_id; request_hash; status','Projection of PAYMENT_TRANSACTION','Atomic key claim, no second transaction']) ]
]
# relation source index,target index, source cardinality,target cardinality, label, optional explicit route
ER_LINKS=[
 [(0,1,'1','0..*','starts'),(1,2,'1','0..*','records'),(2,3,'1','0..*','interpreted as'),(1,4,'1','0..*','streams'),(1,5,'1','0..*','produces')],
 [(0,1,'1','1','has stock'),(0,2,'0..1','0..*','selected in'),(2,3,'0..1','0..*','snapshotted as'),(3,4,'1','0..1','fulfilled as'),(5,4,'1','0..1','valid success determines')],
 [(0,1,'1','0..*','review attempts'),(1,2,'1','0..1','approved decision binds'),(2,3,'1','0..1','authorizes'),(4,3,'1','0..*','selected credential'),(2,5,'1','1..*','merchant signature'),(3,5,'1','1..*','wallet signature')],
 [(0,1,'0..1','0..*','session context'),(2,1,'0..1','0..*','transaction context'),(1,3,'1','0..1','details projection'),(1,5,'0..*','0..*','derived grouping')],
 [(0,1,'1','0..*','funds'),(1,2,'1','0..1','approved debit'),(1,3,'1','0..1','success receipt'),(4,1,'1','0..1','authorizes'),(1,5,'1','1','key/result projection')]
]
ER_POS=[
 [(70,180),(710,180),(710,550),(70,550),(710,920),(70,920)],
 [(70,180),(710,180),(70,550),(710,550),(710,920),(70,920)],
 [(70,180),(710,180),(710,550),(70,550),(70,920),(710,920)],
 [(70,180),(710,180),(70,550),(710,550),(70,920),(710,920)],
 [(70,180),(710,180),(710,550),(70,550),(70,920),(710,920)]
]
ER_NOTES=[
 'Proposed decomposition: REQUEST_RECORD, INTENT_CONSTRAINT and PROGRESS_UPDATE support the assigned records/UI;\noriginal_intent and constraints remain the established session snapshot. No intent mandate or autonomous purchase is assumed.',
 'Proposed baseline cart has at most one selected product; each checkout snapshots one product and quantity (FR-06).\nStock decreases only with valid successful payment, atomically with one order completion. Cart changes require a new checkout/review.',
 'Mandate/signature attributes include shared MANDATE metadata (schema, issuer, issued/expiry times, binding).\nSIGNATURE is linked to either mandate through its shared MANDATE key, not to both at once. Only approved valid reviews bind CheckoutMandate.',
 'AUDIT_EVENT is append-only. Trace IDs are required; pre-payment and health events may have null transaction/session references.\nViews are conceptual query projections, not new mandatory tables. Health data is operational; no audit update/delete is modeled.',
 'Single simulated debit-entry model follows the overall ER. Ledger and receipt are optional until authorization succeeds.\nAtomic unique key + request hash prevent races/replay; same key and same payload returns prior result; changed payload is rejected.'
]

def relation(d,a,b,left,right,label,dashed=False):
    ax,ay,aw,ah=d.boxes[a];bx,by,bw,bh=d.boxes[b]
    style='endArrow=none;startArrow=none;'+('dashed=1;' if dashed else '')
    # Endpoint cardinalities use editable edge labels, close to each attached entity.
    if ay==by:
        if ax<bx: style+='exitX=1;exitY=0.5;entryX=0;entryY=0.5;'
        else:style+='exitX=0;exitY=0.5;entryX=1;entryY=0.5;'
        points=None
    elif ax==bx:
        style+=('exitX=0.5;exitY=1;entryX=0.5;entryY=0;' if ay<by else 'exitX=0.5;exitY=0;entryX=0.5;entryY=1;')
        points=None
        # Long vertical relations go outside intermediate nodes.
        if abs(ay-by)>400:
            channel=1330 if ax>500 else 20
            style='endArrow=none;startArrow=none;'+('dashed=1;' if dashed else '')+('exitX=1;exitY=0.7;entryX=1;entryY=0.5;' if ax>500 else 'exitX=0;exitY=0.7;entryX=0;entryY=0.5;')
            points=[(channel,ay+ah*.7),(channel,by+bh*.5)]
    else:
        # Diagonal links are routed in the free horizontal gutter between rows.
        mid=(ay+ah+by)/2 if ay<by else (by+bh+ay)/2
        port=.25 if ax>bx else .75
        targetport=.75 if ax>bx else .25
        style+=f'exitX={port};entryX={targetport};'+('exitY=1;entryY=0;' if ay<by else 'exitY=0;entryY=1;')
        points=[(ax+aw*port,mid),(bx+bw*targetport,mid)]
        if abs(ay-by)>400:
            channel=1370 if ax>500 else 20
            gutter=by-50 if ay<by else by+bh+50
            style='endArrow=none;startArrow=none;'+('dashed=1;' if dashed else '')+('exitX=1;' if ax>500 else 'exitX=0;')+'exitY=0.9;entryX=0.5;'+('entryY=0;' if ay<by else 'entryY=1;')
            points=[(channel,ay+ah*.9),(channel,gutter),(bx+bw/2,gutter)]
            if ax<500 and ay<by:
                gutter=by+bh+30
                style='endArrow=none;startArrow=none;'+('dashed=1;' if dashed else '')+'exitX=0;exitY=0.9;entryX=0.5;entryY=1;'
                points=[(channel,ay+ah*.9),(channel,gutter),(bx+bw/2,gutter)]
            elif ax<500 and ay>by:
                style='endArrow=none;startArrow=none;exitX=0;exitY=0.7;entryX=1;entryY=0.2;'
                points=[(20,ay+ah*.7),(20,145),(1370,145),(1370,by+bh*.2)]
    if dashed:style+='endArrow=open;'
    e=d.edge(a,b,label,style,points)
    if ax<500 and ay<by and ax!=bx and abs(ay-by)>400:
        e.find('mxGeometry').set('x','0.55')
    for val,pos in [(left,-.82),(right,.82)]:
        d.n+=1;c=ET.SubElement(d.root,'mxCell',id='mult'+str(d.n),value=val,vertex='1',connectable='0',parent=e.get('id'),style='edgeLabel;html=1;align=center;verticalAlign=middle;resizable=0;fontSize=13;labelBackgroundColor=#ffffff;')
        g=ET.SubElement(c,'mxGeometry',x=str(pos),y='0',relative='1',**{'as':'geometry'});ET.SubElement(g,'mxPoint',x='0',y='-15',**{'as':'offset'})

def entity(d,name,rows,x,y,isclass=False):
    w=470;h=250
    d.vertex('',x,y,w,h,'rounded=0;fillColor=#ffffff;',track=False)
    head=d.vertex(html.escape(name),x,y,w,46,f'fontStyle=1;fontSize=16;align=center;fillColor={PALE};',track=False)
    if not isclass:
        d.text('\n'.join(rows),x+14,y+58,w-28,h-70,14)
    else:
        attrs,ops=rows
        d.text('\n'.join(attrs),x+14,y+54,w-28,79,14)
        d.edge(start=(x,y+140),end=(x+w,y+140),style='edgeStyle=none;endArrow=none;strokeColor=#607085;')
        d.text('\n'.join(ops),x+14,y+150,w-28,90,14)
    # Separate transparent connection box keeps compartments fully editable.
    box=d.vertex('',x,y,w,h,'fillColor=none;strokeColor=none;',track=True)
    return box

def er(i):
    _,owner,title,refs=MEMBERS[i];d=Diagram(title,owner,'ER',1420,1370)
    ids=[entity(d,n,rows,*xy) for (n,rows),xy in zip(ER[i],ER_POS[i])]
    for a,b,lc,rc,label in ER_LINKS[i]:relation(d,ids[a],ids[b],lc,rc,label,'projection' in label or 'grouping' in label)
    d.note(ER_NOTES[i]+'\nNotation: endpoint min..max cardinalities; PK primary key, FK foreign key, UQ unique. All schema details are design candidates.',1230)
    return d

# Actions: lane, label. Decision: lane, question, passing guard, failure action, failure guard.
ACT=[
 (['Shopper','Shopping Agent','Merchant / Wallet'],[
  (0,'Submit natural-language purchase request'),(1,'Store session, original intent and trace ID'),(1,'Interpret constraints through LLM adapter'),(1,'Constraints clear?','[yes]','Ask shopper to clarify; await new request','[no]'),(2,'Merchant: search catalogue deterministically'),(1,'Matching products?','[yes]','Return no matches and actionable progress','[no]'),(1,'Present results; stream request progress'),(0,'Select product and quantity'),(2,'Merchant: create validated checkout terms'),(2,'Wallet: review exact terms and obtain decision'),(1,'Stream approval/payment outcome; emit audit event')]),
 (['Shopper / Shopping Agent','Merchant and Cart','Wallet / Mock Bank'],[
  (0,'Browse catalogue; choose product and quantity'),(1,'Update cart selection'),(1,'Current price and stock valid?','[valid]','Reject checkout; return updated terms','[invalid]'),(1,'Create expiring checkout snapshot; sign terms'),(2,'Wallet: display exact terms; obtain explicit decision'),(2,'Approved and evidence valid?','[yes]','Return rejection; no payment execution','[no]'),(2,'Mock Bank: verify mandate and decide payment'),(1,'Valid successful result with matching binding?','[yes]','Keep order incomplete; show rejection/pending','[no]'),(1,'Already completed for transaction/key?','[no]','Return existing order; no second stock change','[yes]'),(1,'Atomically complete order and reduce inventory'),(1,'Emit audit event and return order confirmation')]),
 (['Shopper','Secure Wallet','Merchant / Mock Bank'],[
  (2,'Merchant: supply signed checkout terms'),(1,'Verify schema, signature, expiry, identity and binding'),(1,'Checkout evidence valid?','[valid]','Reject invalid/expired evidence; emit audit','[invalid]'),(1,'Display item, amount, merchant, expiry, constraints'),(0,'Make explicit approval or rejection decision'),(1,'Approved and exact terms still valid?','[approved]','Record rejected/expired review; no mandates','[rejected / expired]'),(1,'Record approval bound to exact checkout hash'),(2,'Merchant: bind/sign approved CheckoutMandate'),(1,'Create/sign bound PaymentMandate with mock credential'),(2,'Receiving service: independently verify mandate'),(2,'Mandate valid?','[valid]','Return structured rejection; emit audit','[invalid]'),(2,'Accept for deterministic processing; emit audit')]),
 (['Source component','Audit service / store','Authorized dashboard user'],[
  (0,'Emit redacted event with trace, actor, action and outcome'),(1,'Validate schema and required event data'),(1,'Event valid?','[valid]','Return structured event rejection','[invalid]'),(1,'Append immutable AUDIT_EVENT; preserve identifiers'),(1,'Correlate trace and available transaction/session IDs'),(1,'Make chronological timeline searchable'),(2,'Search by trace / transaction; inspect errors'),(1,'Check role authorization?','[authorized]','Deny access to audit search','[unauthorized]'),(1,'Read timeline and current component health'),(2,'Display redacted results and health status')]),
 (['Wallet','Mock Bank','Ledger / result store'],[
  (0,'Submit payment evidence, trace ID and idempotency key'),(1,'Verify schema, signature, expiry, identity and binding'),(1,'Evidence valid?','[valid]','Reject invalid evidence without debit','[invalid]'),(2,'Atomically claim key; compare request hash'),(1,'New key?','[new]','Same payload: prior result; changed: conflict','[existing]'),(1,'Check account status, balance and spending limits'),(1,'Account, balance and limits valid?','[valid]','Record decline and structured reason; no ledger','[invalid]'),(2,'Atomically authorize, debit once and write ledger entry'),(2,'Store one decision and receipt linked to transaction'),(1,'Emit redacted audit event with trace/transaction IDs'),(0,'Receive result; Merchant validates before completion')])
]
def activity(i):
    lanes,steps=ACT[i];_,owner,title,refs=MEMBERS[i];w=1640;h=320+len(steps)*155+140
    d=Diagram(title,owner,'Activity',w,h)
    for n,lane in enumerate(lanes):
        d.vertex(html.escape(lane),40+n*520,155,520,h-300,'swimlane;horizontal=1;startSize=45;fillColor=#ffffff;fontStyle=1;fontSize=16;',track=False)
    lane=steps[0][0];x=40+lane*520+170
    previous=d.vertex('',x-12,220,24,24,'ellipse;fillColor=#243247;strokeColor=#243247;')
    previous_guard=''
    for k,s in enumerate(steps):
        lane,label=s[:2];x=40+lane*520+35;y=285+k*155
        if len(s)>2:
            node=d.vertex(html.escape(label),x+40,y,180,90,'rhombus;align=center;fontSize=13;spacing=5;')
            fail=d.vertex(html.escape(s[3]),x+315,y,155,80,'rounded=1;arcSize=16;align=center;fontSize=12;spacing=7;')
            d.edge(node,fail,s[4],'exitX=1;exitY=0.5;entryX=0;entryY=0.5;')
            final=d.vertex('',x+378,y+90,28,28,'ellipse;fillColor=#ffffff;strokeColor=#243247;strokeWidth=2;')
            d.vertex('',x+384,y+96,16,16,'ellipse;fillColor=#243247;strokeColor=#243247;',track=False)
            d.edge(fail,final,style='exitX=0.5;exitY=1;entryX=0.5;entryY=0;')
        else:node=d.vertex(html.escape(label),x,y,260,70,'rounded=1;arcSize=16;align=center;')
        # Waypoints use the empty inter-row gutter when responsibility changes.
        px,py,pw,ph=d.boxes[previous];nx,ny,nw,nh=d.boxes[node]
        pts=None if px+pw/2==nx+nw/2 else [(px+pw/2,ny-28),(nx+nw/2,ny-28)]
        d.edge(previous,node,previous_guard,'exitX=0.5;exitY=1;entryX=0.5;entryY=0;',pts)
        previous=node;previous_guard=s[2] if len(s)>2 else ''
    px,py,pw,ph=d.boxes[previous];fin=d.vertex('',px+pw/2-14,py+115,28,28,'ellipse;fillColor=#ffffff;strokeColor=#243247;strokeWidth=2;')
    d.vertex('',px+pw/2-8,py+121,16,16,'ellipse;fillColor=#243247;strokeColor=#243247;',track=False)
    d.edge(previous,fin,previous_guard,'exitX=0.5;exitY=1;entryX=0.5;entryY=0;')
    d.note('Each failure exit ends this attempt; clarification or changed terms start a new attempt with renewed review.\nCritical transitions emit redacted append-only audit events. Role checks and deterministic controls apply. Requirements: '+refs,h-110)
    return d

# Class attributes and operations are proposed signatures; established service/domain names retained.
CLASSES=[
 [('ShoppingAgent',['- agentId: String','- principalId: String','- provider: String'],['+ interpretIntent(request): Constraints','+ searchProducts(criteria): Product[]','+ requestCheckout(selection): Checkout']),('ShoppingSession',['- sessionId: String; traceId: String','- originalIntent: String','- status: SessionStatus'],['+ recordRequest(request): void','+ updateProgress(status): void','+ close(): void']),('RequestRecord [proposed]',['- requestId: String','- requestText: String','- capturedAt: DateTime'],['+ capture(request): void','+ getConstraints(): Constraints']),('Constraints [proposed]',['- budget: Decimal?','- criteria: Map','- quantity: Integer'],['+ isComplete(): Boolean','+ toSearchCriteria(): Map']),('MerchantCatalogue [interface]',['<<external Merchant responsibility>>'],['+ searchCatalogue(criteria): Product[]','+ createCheckout(selection): Checkout']),('ProgressStream [proposed]',['- sessionId: String','- lastStatus: SessionStatus'],['+ publish(status): void','+ subscribe(sessionId): Stream'])],
 [('MerchantService',['- merchantId: String','- principalId: String','- catalogueVersion: String'],['+ searchCatalogue(criteria): Product[]','+ createCheckout(item, qty): Checkout','+ completeOrder(result): Order']),('Product',['- productId: String; name: String','- unitPrice: Decimal','- stockQuantity: Integer'],['+ isAvailable(qty): Boolean']),('Cart [proposed]',['- cartId: String; sessionId: String','- selectedProduct: Product?','- quantity: Integer'],['+ select(product, qty): void','+ clear(): void']),('Checkout',['- checkoutId: String; status: Status','- total: Decimal; quantity: Integer','- expiresAt: DateTime'],['+ calculateTotal(): Decimal','+ validateCurrentTerms(): Boolean','+ expire(): void']),('Order',['- orderId: String; status: Status','- transactionId: String','- completedAt: DateTime?'],['+ complete(validSuccess): void','+ reject(reason): void']),('PaymentResultValidator [proposed]',['- acceptedSchemaVersion: String','<<external result is untrusted>>'],['+ verifyBinding(result, checkout): Boolean','+ isSuccessful(result): Boolean','+ isAlreadyCompleted(txId): Boolean'])],
 [('WalletService',['- walletId: String','- principalId: String','- signingKeyRef: String'],['+ reviewCheckout(checkout): void','+ obtainApproval(): Boolean','+ createPaymentMandate(): PaymentMandate']),('ApprovalRequest [proposed class]',['- approvalId: String; status: Status','- checkoutHash: String','- decidedAt: DateTime?'],['+ approve(exactTerms): void','+ reject(reason): void']),('CheckoutMandate',['- mandateId: String; checkoutHash: String','- approvedPrice: Decimal','- expiresAt: DateTime'],['+ signByMerchant(): void','+ matchesCheckout(checkout): Boolean']),('PaymentMandate',['- mandateId: String; walletId: String','- credentialRef: String','- approvedAt: DateTime'],['+ bindToCheckout(checkout): void','+ signByWallet(): void']),('MandateVerifier [proposed]',['- schemaVersion: String','<<deterministic verification>>'],['+ verifySchemaAndSignature(m): Boolean','+ verifyExpiryIdentityBinding(m): Boolean','+ verifyConstraints(m): Boolean']),('MockCredential [proposed class]',['- credentialRef: String','- accountId: String; status: Status','<<mock values only>>'],['+ isUsable(): Boolean'])],
 [('AuditService',['- auditStoreId: String','- retentionMode: AppendOnly'],['+ collectEvent(event): void','+ searchByTrace(traceId): AuditEvent[]','+ buildTimeline(txId): AuditEvent[]']),('AuditEvent',['- eventId: String; traceId: String','- transactionId: String?; actor: String','- action: String; timestamp: DateTime'],['+ validateRequiredFields(): Boolean','+ outcome(): String','<<immutable after append>>']),('EventStore [proposed]',['<<append-only repository>>','- storageRef: String'],['+ append(event): void','+ findByTrace(traceId): AuditEvent[]','+ findByTransaction(txId): AuditEvent[]']),('AuditSearch [proposed]',['- filters: SearchCriteria','<<read-only / role-authorized>>'],['+ chronological(events): AuditEvent[]','+ inspectErrors(events): AuditEvent[]']),('HealthMonitor [proposed]',['- componentEndpoints: Map','- checkedAt: DateTime'],['+ getServiceHealth(): ServiceStatus[]']),('AuditDashboard [proposed]',['- selectedTraceId: String?','- selectedTransactionId: String?'],['+ displayTimeline(events): void','+ displayHealth(statuses): void'])],
 [('MockBankService',['- bankId: String','- principalId: String'],['+ verifyMandate(m): Boolean','+ checkBalanceAndLimits(a, amount): Boolean','+ authorizePayment(m): PaymentTransaction']),('Account',['- accountId: String; balance: Decimal','- dailyLimit: Decimal; status: Status','- perTxnLimit: Decimal'],['+ canAuthorize(amount): Boolean','+ debit(amount): void']),('PaymentTransaction',['- transactionId: String; status: Status','- idempotencyKey: String','- amount: Decimal; decisionReason: String'],['+ authorize(): void','+ decline(reason): void','+ generateReceipt(): String']),('IdempotencyGuard [proposed]',['- requestHash: String','<<atomic unique key claim>>'],['+ claimOrGet(key, hash): Result','+ rejectConflictingReuse(): void']),('LedgerEntry [proposed class]',['- entryId: String; transactionId: String','- amount: Decimal','- balanceAfter: Decimal'],['+ recordOnce(transaction): void']),('Receipt [proposed class]',['- receiptId: String; transactionId: String','- totalAmount: Decimal','- issuedAt: DateTime'],['+ issueForAuthorized(transaction): void'])]
]
CLASS_LINKS=[
 [(0,1,'1','0..*','manages'),(1,2,'1','0..*','records'),(2,3,'1','1','interpreted constraints'),(0,4,'','','queries / checkout dependency'),(1,5,'1','0..*','publishes progress')],
 [(0,1,'1','0..*','catalogues'),(0,2,'1','0..*','manages'),(2,3,'0..1','0..*','creates snapshots'),(3,4,'1','0..1','produces after valid success'),(5,4,'','','guards completion')],
 [(0,1,'1','0..*','obtains decision'),(1,2,'1','0..1','approved decision binds'),(2,3,'1','0..1','bound evidence'),(0,4,'','','uses verifier'),(5,3,'1','0..*','selected credential')],
 [(0,1,'1','0..*','collects'),(0,2,'1','1','uses append-only store'),(2,3,'1','1','queried by'),(0,4,'','','uses health interface'),(3,5,'','','returns redacted results')],
 [(0,1,'1','0..*','checks account'),(0,2,'1','0..*','records decision'),(2,3,'1','1','guarded by'),(2,4,'1','0..1','records approved debit'),(2,5,'1','0..1','issues success receipt')]
]
def classes(i):
    _,owner,title,refs=MEMBERS[i];d=Diagram(title,owner,'Class',1420,1370)
    ids=[entity(d,n,(attrs,ops),*xy,True) for (n,attrs,ops),xy in zip(CLASSES[i],ER_POS[i])]
    for a,b,l,r,label in CLASS_LINKS[i]:relation(d,ids[a],ids[b],l,r,label,not bool(l))
    d.note('All attributes, method signatures and helper classes are proposed design candidates; named service/domain concepts reuse the overall UML.\nSolid line: association with multiplicities; dashed line: dependency. No new inheritance is assumed. '+UC_NOTES[i].split('\n')[0],1230)
    return d

# Sequence instructions: call/return actor indices; self calls show local deterministic responsibilities.
SEQUENCES=[
 (['shopper: User','agent: ShoppingAgent','merchant: MerchantService','wallet: WalletService','audit: AuditService'],[
  ('call',0,1,'startShoppingSession(purchaseRequest)'),('self',1,1,'recordRequest(); interpretIntent(request)'),('call',1,4,'collectEvent(REQUEST_CAPTURED, traceId)'),('call',1,2,'searchCatalogue(criteria)'),('ret',2,1,'matchingProducts(merchant, price, availability)'),('alt','[products found]'),('ret',1,0,'presentProductOptions(results); streamProgress()'),('call',0,1,'selectProduct(productId, quantity)'),('call',1,2,'createCheckout(selection)'),('ret',2,1,'validatedCheckout + signedMerchantTerms'),('call',1,3,'reviewCheckout(checkout, signedMerchantTerms)'),('ret',3,1,'approval / rejection / pending status'),('ret',1,0,'streamProgress(checkout, approval, payment status)'),('else','[no matching products]'),('ret',1,0,'noMatches(criteria); requestRefinement()'),('end',),('call',1,4,'collectEvent(PROGRESS_UPDATED, traceId, transactionId?)')]),
 (['agent: ShoppingAgent','merchant: MerchantService','wallet: WalletService','bank: MockBankService','audit: AuditService'],[
  ('call',0,1,'createCheckout(productId, quantity)'),('self',1,1,'validatePriceAndStock(checkout)'),('alt','[price and stock valid]'),('ret',1,0,'checkout + signedMerchantTerms'),('call',0,2,'reviewCheckout(checkout, signedMerchantTerms)'),('alt','[explicit approval and unchanged valid terms]'),('call',2,1,'bindApprovedCheckout(approval, checkoutHash)'),('ret',1,2,'signed CheckoutMandate'),('self',2,2,'createPaymentMandate(); signByWallet()'),('call',2,3,'authorizePayment(paymentMandate, idempotencyKey)'),('ret',3,1,'paymentResult(transactionId, checkoutHash, amount, status)'),('self',1,1,'validatePaymentResult(binding, authenticity, status)'),('alt','[valid success and not previously completed]'),('self',1,1,'atomic completeOrder() + inventory update'),('call',1,4,'collectEvent(ORDER_COMPLETED, traceId, transactionId)'),('ret',1,0,'orderConfirmation(orderId, receipt)'),('else','[replay / invalid result / decline / pending]'),('ret',1,0,'existingOrder OR structured rejection/pending; no stock change'),('end',),('else','[approval rejected or terms expired/changed]'),('ret',2,0,'rejection or freshReviewRequired; no payment'),('end',),('else','[price or stock invalid]'),('ret',1,0,'checkoutRejected(currentTerms)'),('end',)]),
 (['shopper: User','wallet: WalletService','merchant: MerchantService','bank: MockBankService','audit: AuditService'],[
  ('call',2,1,'reviewCheckout(checkout, signedMerchantTerms)'),('self',1,1,'verifyMandate(schema, signature, expiry, identity, binding)'),('alt','[checkout evidence valid]'),('call',1,0,'displayExactTerms(item, merchant, amount, expiry, constraints)'),('ret',0,1,'approve OR reject'),('alt','[explicit approval; unchanged valid terms]'),('self',1,1,'recordApproval(exactCheckoutHash)'),('call',1,2,'bindApprovedCheckout(approval, checkoutHash)'),('self',2,2,'revalidateTerms(); signByMerchant()'),('ret',2,1,'approved CheckoutMandate OR renewedReviewRequired'),('alt','[approved CheckoutMandate verified]'),('self',1,1,'createPaymentMandate(approval, credentialRef); signByWallet()'),('call',1,3,'authorizePayment(paymentMandate, idempotencyKey)'),('self',3,3,'verifyMandate(schema, signature, expiry, identity, binding, constraints)'),('ret',3,1,'verified payment decision OR structured rejection'),('call',1,4,'collectEvent(APPROVAL_AND_PAYMENT_OUTCOME, traceId, txId?)'),('ret',1,0,'display payment status / receipt'),('else','[merchant terms changed or invalid]'),('ret',1,0,'freshReviewRequired; no PaymentMandate'),('end',),('else','[rejected / expired]'),('self',1,1,'recordRejectedReview(); no approved mandates'),('call',1,4,'collectEvent(USER_REJECTED, traceId)'),('ret',1,0,'purchase not authorized'),('end',),('else','[checkout evidence invalid]'),('call',1,4,'collectEvent(MANDATE_REJECTED, traceId)'),('ret',1,0,'structured validation failure; no mandate creation'),('end',)]),
 (['source: Component','audit: AuditService','store: EventStore','dashboard: AuditDashboard','health: HealthMonitor'],[
  ('call',0,1,'collectEvent(event, traceId, transactionId?)'),('self',1,1,'validateRequiredFields(); redactSensitiveDetails()'),('alt','[event valid]'),('call',1,2,'appendImmutable(event)'),('ret',2,1,'stored eventId'),('ret',1,0,'eventAccepted(eventId)'),('else','[event invalid]'),('ret',1,0,'structured event rejection'),('end',),('call',3,1,'searchByTrace(traceId) / buildTimeline(transactionId)'),('self',1,1,'authorizeRole(search)'),('alt','[authorized]'),('call',1,2,'findByTrace / findByTransaction'),('ret',2,1,'immutable events ordered by timestamp'),('call',1,4,'getServiceHealth()'),('ret',4,1,'component statuses and checkedAt'),('ret',1,3,'timeline, verification outcomes, errors, health'),('else','[unauthorized]'),('ret',1,3,'accessDenied'),('end',)]),
 (['wallet: WalletService','bank: MockBankService','store: PaymentStore','merchant: MerchantService','audit: AuditService'],[
  ('call',0,1,'authorizePayment(paymentMandate, idempotencyKey)'),('self',1,1,'verifyMandate(schema, signature, expiry, identity, binding)'),('alt','[evidence valid]'),('call',1,2,'atomic claimOrGet(key, requestHash)'),('ret',2,1,'new claim OR previous result OR key conflict'),('alt','[new key]'),('self',1,1,'checkAccountStatus(); checkBalanceAndLimits()'),('alt','[account, balance and limits valid]'),('call',1,2,'atomic debit + one ledger entry + decision + receipt'),('ret',2,1,'paymentApproved(transactionId, receipt)'),('else','[insufficient funds / limits / account invalid]'),('call',1,2,'recordDecline(transactionId, reason); no ledger'),('ret',2,1,'paymentDeclined(reason)'),('end',),('else','[same key and same payload]'),('self',1,1,'return prior result; no second execution'),('else','[same key and different payload]'),('self',1,1,'rejectIdempotencyConflict(); no debit'),('end',),('else','[evidence invalid / altered / expired]'),('self',1,1,'rejectEvidence(); no debit'),('end',),('call',1,4,'collectEvent(PAYMENT_OUTCOME, traceId, transactionId?)'),('ret',1,0,'receipt OR structured rejection/pending'),('call',0,3,'paymentResult(bound to checkout)'),('self',3,3,'verify success and binding; complete once only')])
]

def sequence(i):
    names,steps=SEQUENCES[i];_,owner,title,refs=MEMBERS[i]
    # First measure fragments and message rows, then put frames behind lifelines/messages.
    events=[];frames=[];stack=[];y=290
    for s in steps:
        if s[0]=='alt':
            f={'y':y,'guards':[(y,s[1])],'depth':len(stack),'end':None};frames.append(f);stack.append(f);events.append(('guard',y,s[1],len(stack)-1));y+=80
        elif s[0]=='else':
            events.append(('else',y,s[1],len(stack)-1));stack[-1]['guards'].append((y,s[1]));y+=80
        elif s[0]=='end':stack.pop()['end']=y;y+=70
        else:events.append(('message',y,s));y+=85 if s[0]=='self' else 70
    h=y+170;w=1720;d=Diagram(title,owner,'Sequence',w,h)
    for f in frames:
        x=40+f['depth']*15
        d.vertex('',x,f['y']-8,w-80-30*f['depth'],f['end']-f['y']+8,'rounded=0;fillColor=none;strokeWidth=1;',track=False)
        d.vertex('alt',x,f['y']-8,60,30,'shape=umlFrame;fillColor=#eef3f8;align=left;fontStyle=1;',track=False)
    xs=[170+340*k for k in range(5)]
    for x,name in zip(xs,names):
        d.vertex(html.escape(name),x-130,175,260,60,'rounded=0;align=center;fontStyle=1;fillColor=#eef3f8;',track=False)
        d.edge(start=(x,235),end=(x,y+10),style='edgeStyle=none;endArrow=none;dashed=1;strokeColor=#8995a5;')
    for ev in events:
        if ev[0] in ('guard','else'):
            kind,yy,label,depth=ev
            if kind=='else':d.edge(start=(40+depth*15,yy-8),end=(w-40-depth*15,yy-8),style='edgeStyle=none;endArrow=none;dashed=1;')
            d.text(label,115+depth*15,yy,1450-depth*30,32,13,True)
        else:
            _,yy,(kind,a,b,label)=ev;xa=xs[a];xb=xs[b]
            if kind=='self':
                d.vertex('',xa-6,yy-8,12,57,'fillColor=#eef3f8;',track=False)
                d.edge(start=(xa+6,yy),end=(xa+6,yy+40),points=[(xa+110,yy),(xa+110,yy+40)],style='endArrow=block;')
                d.text(label,xa-120,yy-48,300,45,12,False,'center')
            else:
                if kind=='call':d.vertex('',xb-6,yy-8,12,28,'fillColor=#eef3f8;',track=False)
                d.edge(start=(xa,yy),end=(xb,yy),style='edgeStyle=none;'+('dashed=1;endArrow=open;' if kind=='ret' else 'endArrow=block;'))
                lx=min(xa,xb);ww=abs(xb-xa)
                # Allow two lines for adjacent lifelines while preserving each message row.
                d.text(label,lx+8,yy-43,ww-16,38,12,False,'center')
    d.note('Solid filled arrow: call; dashed open arrow: return. Thin rectangles: execution; alt operands are mutually exclusive.\nMessages and helper APIs are proposed contracts. All requests carry trace IDs; transaction IDs are propagated when allocated. '+refs,h-110)
    return d

KINDS=[('01_Use_Case',use_case),('02_ER',er),('03_Activity',activity),('04_Sequence',sequence),('05_Class',classes)]

def validate_xml(path):
    m=ET.parse(path).getroot();pages=m.findall('diagram');assert pages
    for page in pages:
        root=page.find('mxGraphModel/root');assert root is not None
        ids=[x.get('id') for x in root];assert len(ids)==len(set(ids)),path
        for c in root:
            for attr in ['source','target','parent']:
                if c.get(attr):assert c.get(attr) in ids,(path,c.get('id'),attr)
            if c.get('vertex')=='1' and c.get('connectable')!='0':
                g=c.find('mxGeometry'); assert g is not None
                assert float(g.get('width','0'))>0 and float(g.get('height','0'))>0
    return len(pages)

def build():
    OUT.mkdir(parents=True,exist_ok=True);TMP.mkdir(parents=True,exist_ok=True)
    hashes={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in SOURCES}
    manifest=[]
    for i,(folder,owner,title,refs) in enumerate(MEMBERS):
        dest=OUT/folder;dest.mkdir(exist_ok=True)
        combined=ET.Element('mxfile',host='app.diagrams.net',type='device')
        for stem,fn in KINDS:
            d=fn(i);p=dest/(stem+'.drawio');old=p.read_bytes() if p.exists() else None;d.save(p);validate_xml(p)
            if old!=p.read_bytes() and p.with_suffix('.pdf').exists():p.with_suffix('.pdf').unlink()
            combined.append(copy.deepcopy(d.page));manifest.append({'member':owner,'component':title,'file':str(p),'kind':d.kind,'requirements':refs})
        ET.indent(combined);p=dest/'00_All_Five_Diagrams.drawio';ET.ElementTree(combined).write(p,encoding='utf-8',xml_declaration=True);assert validate_xml(p)==5
    (TMP/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
    (TMP/'source_hashes.json').write_text(json.dumps(hashes,indent=2),encoding='utf-8')
    print('Created and structurally validated 25 individual pages and 5 combined documents.',flush=True)

def export():
    from pypdf import PdfReader
    manifest=json.loads((TMP/'manifest.json').read_text())
    for row in manifest:
        source=Path(row['file']);pdf=source.with_suffix('.pdf')
        if not pdf.exists():
            for attempt in range(3):
                try:
                    subprocess.run([str(DRAWIO),'--disable-gpu','--export','--format','pdf','--crop','--output',str(pdf),str(source)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=45)
                except subprocess.TimeoutExpired:
                    print('Retrying renderer: '+source.parent.name+'/'+source.stem,flush=True)
                for _ in range(40):
                    if pdf.exists() and pdf.stat().st_size>1000:break
                    time.sleep(.1)
                if pdf.exists() and pdf.stat().st_size>1000:break
        assert pdf.exists() and len(PdfReader(pdf).pages)==1,source
        png=TMP/(source.parent.name+'_'+source.stem)
        subprocess.run([str(POPPLER),'-f','1','-singlefile','-scale-to','1800','-png',str(pdf),str(png)],check=True,capture_output=True,timeout=45)
        row['pdf']=str(pdf);row['preview']=str(png)+'.png';row['xml']='PASS';row['drawio_render']='PASS'
        (TMP/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
        print('Rendered '+source.parent.name+'/'+source.stem,flush=True)
    (TMP/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
    from PIL import Image,ImageDraw
    for i,(folder,owner,title,refs) in enumerate(MEMBERS):
        rows=[r for r in manifest if Path(r['file']).parent.name==folder]
        sheet=Image.new('RGB',(2400,1500),'#dce3eb');dr=ImageDraw.Draw(sheet)
        for j,r in enumerate(rows):
            im=Image.open(r['preview']).convert('RGB');im.thumbnail((770,690))
            x=(j%3)*800+(800-im.width)//2;y=(j//3)*750+40
            sheet.paste(im,(x,y));dr.text((j%3*800+20,j//3*750+10),r['kind'],fill='black')
        sheet.save(TMP/(folder+'_contact.png'))
    print('All 25 native draw.io PDF exports reopened and rasterized successfully.',flush=True)

if __name__=='__main__':
    import sys
    if 'export' in sys.argv:export()
    else:build()
