const fs = require('fs');
const path = require('path');
const zlib = require('zlib');

const outDir = path.join(process.cwd(), 'output', 'diagrams');
fs.mkdirSync(outDir, { recursive: true });
const outPath = path.join(outDir, 'AgentOps_UML_Class_Diagram_Routed.drawio');

const esc = (s) => String(s)
  .replace(/&/g, '&amp;')
  .replace(/</g, '&lt;')
  .replace(/>/g, '&gt;')
  .replace(/"/g, '&quot;');

const cells = [];
const add = (xml) => cells.push(xml);

const classBoxes = [
  { id:'shoppingAgent', name:'ShoppingAgent', x:100, y:180, w:360, h:220,
    attrs:['- agentId: String','- principalId: String','- provider: String','- protocolVersion: String'],
    methods:['+ interpretIntent(request): Constraints','+ searchProducts(criteria): Product[]','+ requestCheckout(selection): Checkout','+ streamProgress(sessionId): void'] },
  { id:'merchantService', name:'MerchantService', x:580, y:180, w:360, h:220,
    attrs:['- merchantId: String','- principalId: String','- catalogueVersion: String'],
    methods:['+ searchCatalogue(criteria): Product[]','+ validatePriceAndStock(checkout): Boolean','+ createCheckout(item, quantity): Checkout','+ completeOrder(result): Order'] },
  { id:'walletService', name:'WalletService', x:1060, y:180, w:360, h:220,
    attrs:['- walletId: String','- principalId: String','- signingKeyRef: String'],
    methods:['+ reviewCheckout(checkout): void','+ obtainApproval(): Boolean','+ createPaymentMandate(): PaymentMandate','+ verifyMandate(mandate): Boolean'] },
  { id:'bankService', name:'MockBankService', x:1580, y:180, w:360, h:238,
    attrs:['- bankId: String','- principalId: String'],
    methods:['+ verifyMandate(mandate): Boolean','+ checkBalanceAndLimits(account, amount): Boolean','+ detectDuplicate(idempotencyKey): Boolean','+ authorizePayment(mandate): PaymentTransaction'] },
  { id:'auditService', name:'AuditService', x:2060, y:180, w:360, h:220,
    attrs:['- auditStoreId: String','- retentionMode: AppendOnly'],
    methods:['+ collectEvent(event): void','+ searchByTrace(traceId): AuditEvent[]','+ buildTimeline(transactionId): AuditEvent[]','+ getServiceHealth(): ServiceStatus[]'] },

  { id:'user', name:'User', x:100, y:540, w:360, h:205,
    attrs:['- userId: String','- displayName: String','- role: UserRole','- status: IdentityStatus'],
    methods:['+ authenticate(): Boolean','+ hasPermission(action): Boolean','+ startShoppingSession(): ShoppingSession'] },
  { id:'session', name:'ShoppingSession', x:100, y:900, w:360, h:238,
    attrs:['- sessionId: String','- originalIntent: String','- constraints: Map','- status: SessionStatus','- traceId: String'],
    methods:['+ recordRequest(request): void','+ updateProgress(status): void','+ close(): void'] },

  { id:'product', name:'Product', x:580, y:540, w:360, h:220,
    attrs:['- productId: String','- name: String','- unitPrice: Decimal','- stockQuantity: Integer','- availability: ProductStatus'],
    methods:['+ isAvailable(quantity): Boolean','+ reserve(quantity): Boolean'] },
  { id:'checkout', name:'Checkout', x:580, y:900, w:360, h:238,
    attrs:['- checkoutId: String','- transactionId: String','- quantity: Integer','- total: Decimal','- expiresAt: DateTime','- status: CheckoutStatus'],
    methods:['+ calculateTotal(): Decimal','+ validateCurrentTerms(): Boolean','+ expire(): void'] },
  { id:'order', name:'Order', x:580, y:1280, w:360, h:205,
    attrs:['- orderId: String','- status: OrderStatus','- total: Decimal','- completedAt: DateTime'],
    methods:['+ complete(payment): void','+ reject(reason): void'] },

  { id:'mandate', name:'&lt;&lt;abstract&gt;&gt; Mandate', x:1060, y:520, w:360, h:272,
    attrs:['# mandateId: String','# schemaVersion: String','# issuedAt: DateTime','# expiresAt: DateTime','# checkoutHash: String','# signature: String'],
    methods:['+ verifySignature(): Boolean','+ isExpired(): Boolean','+ validateBinding(checkout): Boolean'] },
  { id:'checkoutMandate', name:'CheckoutMandate', x:1040, y:920, w:360, h:220,
    attrs:['- merchantId: String','- itemSummary: String','- approvedPrice: Decimal'],
    methods:['+ signByMerchant(): void','+ matchesCheckout(checkout): Boolean'] },
  { id:'paymentMandate', name:'PaymentMandate', x:1460, y:920, w:360, h:238,
    attrs:['- walletId: String','- credentialRef: String','- approvedAt: DateTime','- constraints: Map'],
    methods:['+ bindToCheckout(checkout): void','+ signByWallet(): void'] },

  { id:'account', name:'Account', x:1580, y:540, w:360, h:220,
    attrs:['- accountId: String','- ownerId: String','- balance: Decimal','- dailyLimit: Decimal','- status: AccountStatus'],
    methods:['+ canAuthorize(amount): Boolean','+ debit(amount): void'] },
  { id:'payment', name:'PaymentTransaction', x:1580, y:1280, w:360, h:290,
    attrs:['- transactionId: String','- idempotencyKey: String','- amount: Decimal','- status: PaymentStatus','- decisionReason: String','- receiptId: String'],
    methods:['+ authorize(): void','+ decline(reason): void','+ recordLedgerEntry(): void','+ generateReceipt(): String'] },

  { id:'auditEvent', name:'AuditEvent', x:2060, y:540, w:360, h:272,
    attrs:['- eventId: String','- traceId: String','- transactionId: String','- actor: String','- action: String','- timestamp: DateTime','- outcome: String'],
    methods:['+ validateRequiredFields(): Boolean','+ markImmutable(): void'] }
];

function addClass(c) {
  const headerH = 40;
  const attrH = Math.max(68, c.attrs.length * 22 + 16);
  const requiredMethodH = Math.max(60, c.methods.length * 22 + 16);
  c.h = Math.max(c.h, headerH + attrH + requiredMethodH);
  const methodY = c.y + headerH + attrH;
  const methodH = c.h - headerH - attrH;
  add(`<mxCell id="${c.id}" value="" style="rounded=0;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#334155;strokeWidth=2;shadow=0;" vertex="1" parent="1"><mxGeometry x="${c.x}" y="${c.y}" width="${c.w}" height="${c.h}" as="geometry"/></mxCell>`);
  add(`<mxCell id="${c.id}_headerBg" value="" style="rounded=0;whiteSpace=wrap;html=1;fillColor=#DCEAF7;strokeColor=none;" vertex="1" parent="1"><mxGeometry x="${c.x+1}" y="${c.y+1}" width="${c.w-2}" height="${headerH-1}" as="geometry"/></mxCell>`);
  add(`<mxCell id="${c.id}_header" value="${c.name}" style="text;html=1;strokeColor=none;fillColor=none;align=center;verticalAlign=middle;whiteSpace=wrap;fontSize=16;fontFamily=Arial;fontStyle=1;fontColor=#0F172A;spacing=4;" vertex="1" parent="1"><mxGeometry x="${c.x+8}" y="${c.y+2}" width="${c.w-16}" height="${headerH-4}" as="geometry"/></mxCell>`);
  add(`<mxCell id="${c.id}_sep1" value="" style="shape=line;strokeColor=#334155;strokeWidth=2;" vertex="1" parent="1"><mxGeometry x="${c.x}" y="${c.y+headerH}" width="${c.w}" height="1" as="geometry"/></mxCell>`);
  add(`<mxCell id="${c.id}_attrs" value="${c.attrs.map(esc).join('&lt;br&gt;')}" style="text;html=1;strokeColor=none;fillColor=none;align=left;verticalAlign=top;whiteSpace=wrap;fontSize=13;fontFamily=Arial;fontColor=#1E293B;spacingTop=8;spacingLeft=10;spacingRight=8;" vertex="1" parent="1"><mxGeometry x="${c.x+2}" y="${c.y+headerH+2}" width="${c.w-4}" height="${attrH-3}" as="geometry"/></mxCell>`);
  add(`<mxCell id="${c.id}_sep2" value="" style="shape=line;strokeColor=#334155;strokeWidth=2;" vertex="1" parent="1"><mxGeometry x="${c.x}" y="${methodY}" width="${c.w}" height="1" as="geometry"/></mxCell>`);
  add(`<mxCell id="${c.id}_methods" value="${c.methods.map(esc).join('&lt;br&gt;')}" style="text;html=1;strokeColor=none;fillColor=none;align=left;verticalAlign=top;whiteSpace=wrap;fontSize=13;fontFamily=Arial;fontColor=#1E293B;spacingTop=8;spacingLeft=10;spacingRight=8;" vertex="1" parent="1"><mxGeometry x="${c.x+2}" y="${methodY+2}" width="${c.w-4}" height="${Math.max(20,methodH-4)}" as="geometry"/></mxCell>`);
}

classBoxes.forEach(addClass);

function edge(id, source, target, kind, label, points=[], anchors={}) {
  const base = 'edgeStyle=orthogonalEdgeStyle;orthogonalLoop=1;jettySize=auto;html=1;rounded=0;strokeColor=#334155;strokeWidth=2;fontSize=12;fontFamily=Arial;fontColor=#334155;labelBackgroundColor=#FFFFFF;';
  const style = {
    association:'startArrow=none;endArrow=open;endFill=0;',
    dependency:'dashed=1;dashPattern=8 6;startArrow=none;endArrow=open;endFill=0;',
    aggregation:'startArrow=diamond;startFill=0;endArrow=open;endFill=0;',
    composition:'startArrow=diamond;startFill=1;endArrow=open;endFill=0;',
    generalization:'startArrow=none;endArrow=block;endFill=0;endSize=18;'
  }[kind];
  const pointXml = points.length ? `<Array as="points">${points.map(p=>`<mxPoint x="${p[0]}" y="${p[1]}"/>`).join('')}</Array>` : '';
  const anchorStyle = [
    anchors.exitX == null ? '' : `exitX=${anchors.exitX};`,
    anchors.exitY == null ? '' : `exitY=${anchors.exitY};`,
    anchors.entryX == null ? '' : `entryX=${anchors.entryX};`,
    anchors.entryY == null ? '' : `entryY=${anchors.entryY};`,
    'exitPerimeter=1;entryPerimeter=1;'
  ].join('');
  add(`<mxCell id="${id}" value="${esc(label)}" style="${base}${style}${anchorStyle}" edge="1" parent="1" source="${source}" target="${target}"><mxGeometry relative="1" as="geometry">${pointXml}</mxGeometry></mxCell>`);
}

function label(id, value, x, y, w=56) {
  add(`<mxCell id="${id}" value="${esc(value)}" style="text;html=1;strokeColor=none;fillColor=#FFFFFF;align=center;verticalAlign=middle;whiteSpace=wrap;fontSize=12;fontFamily=Arial;fontColor=#334155;spacing=2;" vertex="1" parent="1"><mxGeometry x="${x}" y="${y}" width="${w}" height="22" as="geometry"/></mxCell>`);
}

// Component interactions (dependencies).
edge('e_agent_merchant','shoppingAgent','merchantService','dependency','queries',[],{exitX:1,exitY:.45,entryX:0,entryY:.45});
edge('e_agent_wallet','shoppingAgent','walletService','dependency','submits mandates',[[298,120],[1230,120]],{exitX:.55,exitY:0,entryX:.47,entryY:0});
edge('e_wallet_bank','walletService','bankService','dependency','submits payment',[],{exitX:1,exitY:.45,entryX:0,entryY:.45});

// Identity and session ownership.
edge('e_user_session','user','session','association','starts',[],{exitX:.5,exitY:1,entryX:.5,entryY:0});
label('m_user_session_1','1',286,770,24); label('m_user_session_many','0..*',280,870,42);
edge('e_agent_session','shoppingAgent','session','composition','manages',[[500,354],[500,1019],[460,1019]],{exitX:1,exitY:.7,entryX:1,entryY:.5});
label('m_agent_session_1','1',466,350,24); label('m_agent_session_many','0..*',462,992,42);

// Merchant aggregate and transaction state.
edge('e_merchant_product','merchantService','product','aggregation','catalogues',[],{exitX:.5,exitY:1,entryX:.5,entryY:0});
label('m_merchant_product_1','1',766,405,24); label('m_merchant_product_many','0..*',758,510,42);
edge('e_merchant_checkout','merchantService','checkout','composition','creates',[[980,279],[980,936],[940,936]],{exitX:1,exitY:.45,entryX:1,entryY:.15});
label('m_merchant_checkout_1','1',946,279,24); label('m_merchant_checkout_many','0..*',942,910,42);
edge('e_checkout_product','checkout','product','association','contains',[],{exitX:.5,exitY:0,entryX:.5,entryY:1});
label('m_checkout_product_checkout','0..*',785,870,42); label('m_checkout_product_product','1',792,772,24);
edge('e_merchant_order','merchantService','order','composition','manages',[[530,312],[530,1382],[580,1382]],{exitX:0,exitY:.6,entryX:0,entryY:.5});
label('m_merchant_order_1','1',540,312,24); label('m_merchant_order_many','0..*',538,1352,42);
edge('e_checkout_order','checkout','order','association','produces',[],{exitX:.5,exitY:1,entryX:.5,entryY:0});
label('m_checkout_order_1','1',766,1175,24); label('m_checkout_order_opt','0..1',758,1252,42);

// AP2 evidence hierarchy and use.
edge('e_checkoutmandate_parent','checkoutMandate','mandate','generalization','',[],{exitX:.556,exitY:0,entryX:.5,entryY:1});
edge('e_paymentmandate_parent','paymentMandate','mandate','generalization','',[[1510,840],[1460,840],[1460,700],[1420,700]],{exitX:.14,exitY:0,entryX:1,entryY:.66});
edge('e_checkout_evidence','checkout','checkoutMandate','association','evidenced by',[],{exitX:1,exitY:.38,entryX:0,entryY:.38});
label('m_checkout_evidence_1a','1',945,970,24); label('m_checkout_evidence_1b','1',1012,970,24);
edge('e_wallet_checkoutmandate','walletService','checkoutMandate','association','verifies',[[1010,320],[1010,860],[1120,860]],{exitX:0,exitY:.64,entryX:.22,entryY:0});
label('m_wallet_checkoutmandate_1','1',1020,392,24); label('m_wallet_checkoutmandate_many','0..*',1080,875,42);
edge('e_wallet_paymentmandate','walletService','paymentMandate','aggregation','',[[1440,300],[1440,1020],[1460,1020]],{exitX:1,exitY:.55,entryX:0,entryY:.42});
label('m_wallet_paymentmandate_1','1',1425,300,24); label('m_wallet_paymentmandate_many','0..*',1412,992,42);

// Mock bank state and idempotent payment recording.
edge('e_bank_account','bankService','account','aggregation','holds',[],{exitX:.5,exitY:1,entryX:.5,entryY:0});
label('m_bank_account_1','1',1766,423,24); label('m_bank_account_many','0..*',1758,510,42);
edge('e_bank_payment','bankService','payment','composition','records',[[1990,330],[1990,1425],[1940,1425]],{exitX:1,exitY:.63,entryX:1,entryY:.5});
label('m_bank_payment_1','1',1952,330,24); label('m_bank_payment_many','0..*',1946,1398,42);
edge('e_payment_mandate','payment','paymentMandate','association','authorizes',[],{exitX:.33,exitY:0,entryX:.67,entryY:1});
label('m_payment_mandate_1a','1',1692,1250,24); label('m_payment_mandate_1b','1',1692,1162,24);
edge('e_payment_order','payment','order','association','settles',[[1760,1660],[760,1660]],{exitX:.5,exitY:1,entryX:.5,entryY:1});
label('m_payment_order_tx','1',1768,1578,24); label('m_payment_order_opt','0..1',770,1494,42);

// Append-only audit event store.
edge('e_audit_event','auditService','auditEvent','aggregation','stores',[],{exitX:.5,exitY:1,entryX:.5,entryY:0});
label('m_audit_event_1','1',2246,405,24); label('m_audit_event_many','0..*',2238,510,42);

// Title and concise legend.
add(`<mxCell id="title" value="AgentPay - Nexus (AgentOps) - UML Class Diagram" style="text;html=1;strokeColor=none;fillColor=none;align=center;verticalAlign=middle;whiteSpace=wrap;fontSize=28;fontFamily=Arial;fontStyle=1;fontColor=#0F172A;" vertex="1" parent="1"><mxGeometry x="610" y="24" width="1300" height="42" as="geometry"/></mxCell>`);
add(`<mxCell id="subtitle" value="Proposal-based domain and component model | AP2 checkout evidence, wallet approval, deterministic mock payment, and append-only audit" style="text;html=1;strokeColor=none;fillColor=none;align=center;verticalAlign=middle;whiteSpace=wrap;fontSize=14;fontFamily=Arial;fontColor=#475569;" vertex="1" parent="1"><mxGeometry x="430" y="68" width="1660" height="28" as="geometry"/></mxCell>`);
add(`<mxCell id="legend" value="Visibility: + public   - private   # protected     |     Solid arrow: association   Dashed arrow: dependency   Hollow diamond: aggregation   Filled diamond: composition   Hollow triangle: generalization" style="rounded=0;whiteSpace=wrap;html=1;align=center;verticalAlign=middle;spacing=8;fillColor=#F8FAFC;strokeColor=#94A3B8;strokeWidth=1;fontSize=12;fontFamily=Arial;fontColor=#334155;" vertex="1" parent="1"><mxGeometry x="260" y="1740" width="2000" height="48" as="geometry"/></mxCell>`);

const xml = `<?xml version="1.0" encoding="UTF-8"?>\n<mxfile host="app.diagrams.net" modified="2026-09-24T00:00:00.000Z" agent="Codex" version="24.7.17">\n  <diagram id="agentops-uml-class" name="AgentOps UML Class Diagram">\n    <mxGraphModel dx="2520" dy="1820" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="2520" pageHeight="1820" math="0" shadow="0">\n      <root>\n        <mxCell id="0"/>\n        <mxCell id="1" parent="0"/>\n        ${cells.join('\n        ')}\n      </root>\n    </mxGraphModel>\n  </diagram>\n</mxfile>\n`;

fs.writeFileSync(outPath, xml, 'utf8');
const graphModel = xml.match(/<mxGraphModel[\s\S]*<\/mxGraphModel>/)[0];
const encodedGraph = encodeURIComponent(graphModel);
const compressedPayload = zlib.deflateRawSync(Buffer.from(encodedGraph, 'utf8')).toString('base64');
const compressedPath = path.join(outDir, 'AgentOps_UML_Class_Diagram_Routed_Compressed.drawio');
const compressedXml = `<?xml version="1.0" encoding="UTF-8"?>\n<mxfile host="app.diagrams.net" modified="2026-09-24T00:00:00.000Z" agent="Codex" version="24.7.17"><diagram id="agentops-uml-class" name="AgentOps UML Class Diagram">${compressedPayload}</diagram></mxfile>\n`;
fs.writeFileSync(compressedPath, compressedXml, 'utf8');
console.log(outPath);
console.log(compressedPath);
