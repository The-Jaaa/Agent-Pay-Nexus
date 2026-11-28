const fs = require('fs');
const path = require('path');

const W = 3000;
const H = 5750;
const laneX = [60, 540, 1020, 1500, 1980, 2460];
const laneW = 480;
const laneNames = [
  'User',
  'Shopping Agent',
  'Merchant & Cart',
  'Secure Wallet & AP2',
  'Mock Bank & Payment',
  'Audit & Monitoring',
];

const cells = [];
const nodes = new Map();
let cellCounter = 1;

function id(prefix = 'c') {
  cellCounter += 1;
  return `${prefix}${cellCounter}`;
}

function esc(value) {
  return String(value)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

function laneCenter(lane) {
  return laneX[lane] + laneW / 2;
}

function vertex(cellId, value, style, x, y, w, h) {
  cells.push(`<mxCell id="${cellId}" value="${esc(value)}" style="${style}" vertex="1" parent="1"><mxGeometry x="${x}" y="${y}" width="${w}" height="${h}" as="geometry"/></mxCell>`);
}

function register(cellId, type, lane, x, y, w, h) {
  nodes.set(cellId, { id: cellId, type, lane, x, y, w, h, cx: x + w / 2, cy: y + h / 2 });
}

function action(cellId, lane, y, label, options = {}) {
  const w = options.w || 350;
  const h = options.h || 82;
  const cx = options.cx || laneCenter(lane);
  const x = cx - w / 2;
  const style = [
    'rounded=1', 'arcSize=18', 'whiteSpace=wrap', 'html=1',
    'align=center', 'verticalAlign=middle', 'spacing=14',
    'fillColor=#EAF3FF', 'strokeColor=#2563EB', 'strokeWidth=2',
    `fontSize=${options.fontSize || 16}`, 'fontFamily=Arial', 'fontStyle=1',
    'fontColor=#0F172A',
  ].join(';') + ';';
  vertex(cellId, label, style, x, y, w, h);
  register(cellId, 'action', lane, x, y, w, h);
}

function decision(cellId, lane, y, label, options = {}) {
  const size = options.size || 140;
  const cx = options.cx || laneCenter(lane);
  const x = cx - size / 2;
  const style = [
    'rhombus', 'whiteSpace=wrap', 'html=1', 'align=center', 'verticalAlign=middle',
    'spacing=12', 'fillColor=#FFF0F6', 'strokeColor=#DB2777', 'strokeWidth=2',
    `fontSize=${options.fontSize || 15}`, 'fontFamily=Arial', 'fontStyle=1', 'fontColor=#831843',
  ].join(';') + ';';
  vertex(cellId, label, style, x, y, size, size);
  register(cellId, 'decision', lane, x, y, size, size);
}

function merge(cellId, lane, y, options = {}) {
  const size = options.size || 90;
  const cx = options.cx || laneCenter(lane);
  const x = cx - size / 2;
  const style = 'rhombus;whiteSpace=wrap;html=1;fillColor=#FFF0F6;strokeColor=#DB2777;strokeWidth=2;';
  vertex(cellId, '', style, x, y, size, size);
  register(cellId, 'merge', lane, x, y, size, size);
}

function initial(cellId, lane, y) {
  const size = 32;
  const x = laneCenter(lane) - size / 2;
  const style = 'ellipse;whiteSpace=wrap;html=1;aspect=fixed;fillColor=#0F172A;strokeColor=#0F172A;strokeWidth=2;';
  vertex(cellId, '', style, x, y, size, size);
  register(cellId, 'initial', lane, x, y, size, size);
}

function finalNode(cellId, lane, y, options = {}) {
  const size = 42;
  const cx = options.cx || laneCenter(lane);
  const x = cx - size / 2;
  const style = 'ellipse;shape=doubleEllipse;margin=5;whiteSpace=wrap;html=1;aspect=fixed;fillColor=#0F172A;strokeColor=#0F172A;strokeWidth=2;';
  vertex(cellId, '', style, x, y, size, size);
  register(cellId, 'final', lane, x, y, size, size);
}

function textLabel(label, x, y, w = 180, h = 30, options = {}) {
  const style = [
    'text', 'html=1', 'strokeColor=none', `fillColor=${options.background || '#FFFFFF'}`,
    'align=center', 'verticalAlign=middle', 'whiteSpace=wrap', 'rounded=1',
    `fontSize=${options.fontSize || 14}`, 'fontFamily=Arial', 'fontStyle=1',
    `fontColor=${options.color || '#9D174D'}`, 'spacing=4',
  ].join(';') + ';';
  vertex(id('label'), label, style, x, y, w, h);
}

function note(cellId, x, y, w, h, label) {
  const style = 'shape=note;whiteSpace=wrap;html=1;backgroundOutline=1;size=18;fillColor=#FFF7D6;strokeColor=#B45309;strokeWidth=2;fontSize=15;fontFamily=Arial;fontStyle=1;fontColor=#78350F;align=center;verticalAlign=middle;spacing=12;';
  vertex(cellId, label, style, x, y, w, h);
}

function edge(cellId, source, target, options = {}) {
  const style = [
    'edgeStyle=orthogonalEdgeStyle', 'rounded=0', 'orthogonalLoop=1', 'jettySize=auto', 'html=1',
    'strokeColor=#334155', 'strokeWidth=2', 'endArrow=block', 'endFill=1', 'endSize=6',
    `exitX=${options.exitX ?? 0.5}`, `exitY=${options.exitY ?? 1}`,
    `entryX=${options.entryX ?? 0.5}`, `entryY=${options.entryY ?? 0}`,
    'exitDx=0', 'exitDy=0', 'entryDx=0', 'entryDy=0',
  ].join(';') + ';';
  const points = options.points?.length
    ? `<Array as="points">${options.points.map(([x, y]) => `<mxPoint x="${x}" y="${y}"/>`).join('')}</Array>`
    : '';
  cells.push(`<mxCell id="${cellId}" value="" style="${style}" edge="1" parent="1" source="${source}" target="${target}"><mxGeometry relative="1" as="geometry">${points}</mxGeometry></mxCell>`);
  if (options.label) {
    textLabel(options.label, options.labelX, options.labelY, options.labelW || 170, 30);
  }
}

// Canvas title and equal-width swimlanes.
vertex('title', 'AgentPay - Nexus - Proposed UML Activity Diagram', 'text;html=1;strokeColor=none;fillColor=none;align=center;verticalAlign=middle;whiteSpace=wrap;fontSize=30;fontFamily=Arial;fontStyle=1;fontColor=#0F172A;', 650, 25, 1700, 45);
vertex('subtitle', 'Strictly based on the approved proposal (pre-implementation)', 'text;html=1;strokeColor=none;fillColor=none;align=center;verticalAlign=middle;whiteSpace=wrap;fontSize=18;fontFamily=Arial;fontColor=#475569;', 850, 75, 1300, 30);

laneNames.forEach((name, lane) => {
  const fill = lane % 2 === 0 ? '#F8FAFC' : '#F1F5F9';
  vertex(`lane${lane}`, '', `rounded=0;whiteSpace=wrap;html=1;fillColor=${fill};strokeColor=#94A3B8;strokeWidth=2;`, laneX[lane], 130, laneW, 5540);
  vertex(`head${lane}`, name, 'rounded=0;whiteSpace=wrap;html=1;align=center;verticalAlign=middle;spacing=10;fillColor=#17324D;strokeColor=#17324D;fontSize=19;fontFamily=Arial;fontStyle=1;fontColor=#FFFFFF;', laneX[lane], 130, laneW, 90);
});

note('auditNote', 2500, 265, 400, 145, 'Components emit traceable events for critical decisions, mandate checks, signatures, and transaction states.');

// Nodes: authentication and request entry.
initial('start', 0, 270);
action('signIn', 0, 330, 'Sign In with Mock Identity');
action('validateIdentity', 1, 465, 'Validate Identity & Role');
decision('authorized', 1, 600, 'Authorized?');
action('unauthorizedError', 1, 805, 'Display Unauthorized-Access Error');
finalNode('unauthorizedFinal', 1, 935, { cx: 965 });
merge('revisionMerge', 0, 730, { size: 72, cx: 105 });
action('submitRequest', 0, 805, 'Submit Shopping Request');

// Nodes: catalogue and validation.
action('captureIntent', 1, 965, 'Capture Intent & Constraints');
action('createIntentMandate', 1, 1085, 'Create Intent Mandate');
action('searchCatalogue', 2, 1215, 'Search Product Catalogue');
decision('productAvailable', 2, 1345, 'Product Available?');
action('showUnavailable', 1, 1535, 'Show Product Unavailable');
decision('reviseUnavailable', 0, 1685, 'Revise Request?');
finalNode('unavailableCancelFinal', 0, 1885);
action('selectItem', 0, 1920, 'Select Item & Quantity');
action('validatePriceInventory', 2, 2070, 'Validate Price & Inventory');
decision('priceStockValid', 2, 2210, 'Price & Stock Valid?');
action('showChangedTerms', 1, 2380, 'Show Changed Price / Inventory');
decision('reviseChanged', 0, 2530, 'Revise Request?');
finalNode('changedCancelFinal', 0, 2715);
action('createCheckoutEvidence', 2, 2380, 'Create & Sign Cart Mandate');

// Nodes: checkout verification and approval.
action('verifyCheckout', 3, 2550, 'Verify Cart Mandate, Signature, Expiry & Identity', { h: 106 });
decision('checkoutValid', 3, 2710, 'Cart Mandate Valid?');
action('checkoutReject', 1, 2890, 'Display Cart-Mandate Rejection');
action('checkoutAudit', 5, 3080, 'Record Cart-Mandate Verification Outcome');
finalNode('checkoutFinal', 5, 3220);
action('displayTerms', 3, 2890, 'Display Exact Item, Price, Merchant, Expiry & Constraints', { h: 106 });
decision('approvePurchase', 0, 3060, 'Approve Purchase?');
action('recordUserReject', 3, 3240, 'Record User Rejection');
action('approvalAudit', 5, 3480, 'Record Approval Outcome');
finalNode('approvalFinal', 5, 3610);
action('createPaymentEvidence', 3, 3390, 'Create & Sign Payment Mandate');

// Nodes: payment and bank decisions.
action('verifyPayment', 4, 3560, 'Verify Payment Mandate, Signature & Expiry', { h: 92 });
decision('paymentEvidenceValid', 4, 3720, 'Payment Mandate Valid?');
action('paymentReject', 1, 3900, 'Display Payment-Mandate Rejection');
action('paymentAudit', 5, 4090, 'Record Payment-Mandate Verification Outcome');
finalNode('paymentFinal', 5, 4230);
action('bankChecks', 4, 3900, 'Check Account, Balance & Transaction Limits', { h: 92 });
decision('fundsSufficient', 4, 4070, 'Funds & Limits Sufficient?');
action('recordDecline', 4, 4250, 'Record Declined Decision', { cx: 2095, w: 210, h: 92, fontSize: 15 });
action('recordApproval', 4, 4250, 'Record Approval, Ledger Entry & Receipt', { cx: 2345, w: 210, h: 92, fontSize: 15 });
merge('bankMerge', 4, 4430);

// Nodes: order completion and final presentation.
action('validateResult', 2, 4600, 'Validate Payment Result');
decision('paymentStatus', 2, 4740, 'Payment Approved?');
action('completeOrder', 2, 4920, 'Complete Order & Update Inventory', { w: 330, h: 88 });
action('leaveIncomplete', 2, 5060, 'Leave Order Incomplete', { w: 330 });
merge('resultMerge', 2, 5220);
action('correlateAudit', 5, 5360, 'Correlate Trace IDs, Verification Results & Transaction Timeline', { h: 106 });
action('displayFinalStatus', 1, 5510, 'Display Confirmation or Rejection Status', { h: 92 });
finalNode('end', 0, 5660);

// Authentication and revision merge flows.
edge('eStartSignIn', 'start', 'signIn');
edge('eSignInIdentity', 'signIn', 'validateIdentity');
edge('eIdentityAuth', 'validateIdentity', 'authorized');
edge('eAuthNo', 'authorized', 'unauthorizedError', { label: '[Unauthorized]', labelX: 820, labelY: 765, labelW: 180 });
edge('eUnauthFinal', 'unauthorizedError', 'unauthorizedFinal', { exitX: 1, exitY: 0.5, entryX: 0.5, entryY: 0, points: [[985, 846], [985, 910], [965, 910]] });
edge('eAuthYes', 'authorized', 'submitRequest', { exitX: 0, exitY: 0.5, entryX: 0.5, entryY: 0, points: [[650, 670], [650, 775], [300, 775]], label: '[Authorized]', labelX: 470, labelY: 740, labelW: 160 });
edge('eRevisionMerge', 'revisionMerge', 'submitRequest', { exitX: 1, exitY: 0.5, entryX: 0, entryY: 0.5, points: [[155, 766], [155, 846]] });
edge('eRequestIntent', 'submitRequest', 'captureIntent');
edge('eIntentMandate', 'captureIntent', 'createIntentMandate');
edge('eIntentSearch', 'createIntentMandate', 'searchCatalogue');
edge('eSearchAvailable', 'searchCatalogue', 'productAvailable');

// Catalogue and price/inventory branches.
edge('eUnavailable', 'productAvailable', 'showUnavailable', { exitX: 0, exitY: 0.5, entryX: 0.5, entryY: 0, points: [[1010, 1415], [780, 1415], [780, 1505]], label: '[Unavailable]', labelX: 850, labelY: 1385, labelW: 180 });
edge('eAvailable', 'productAvailable', 'selectItem', { exitX: 0.5, exitY: 1, entryX: 1, entryY: 0.5, points: [[1260, 1515], [500, 1515], [500, 1961]], label: '[Available]', labelX: 485, labelY: 1485, labelW: 150 });
edge('eShowUnavailRevise', 'showUnavailable', 'reviseUnavailable', { exitX: 0, exitY: 0.5, entryX: 1, entryY: 0.5, points: [[585, 1576], [585, 1755], [370, 1755]] });
edge('eReviseUnavailYes', 'reviseUnavailable', 'revisionMerge', { exitX: 0, exitY: 0.5, entryX: 0, entryY: 0.5, points: [[230, 1755], [30, 1755], [30, 766]], label: '[Revise]', labelX: 20, labelY: 1630, labelW: 130 });
edge('eReviseUnavailNo', 'reviseUnavailable', 'unavailableCancelFinal', { label: '[Cancel]', labelX: 310, labelY: 1855, labelW: 130 });
edge('eSelectValidate', 'selectItem', 'validatePriceInventory', { points: [[300, 2045], [1260, 2045]] });
edge('eValidatePriceDecision', 'validatePriceInventory', 'priceStockValid');
edge('ePriceInvalid', 'priceStockValid', 'showChangedTerms', { exitX: 0, exitY: 0.5, entryX: 0.5, entryY: 0, points: [[1190, 2280], [1000, 2280], [1000, 2350], [780, 2350]], label: '[Invalid]', labelX: 1030, labelY: 2248, labelW: 130 });
edge('ePriceValid', 'priceStockValid', 'createCheckoutEvidence', { label: '[Valid]', labelX: 1285, labelY: 2350, labelW: 120 });
edge('eChangedRevise', 'showChangedTerms', 'reviseChanged', { exitX: 0, exitY: 0.5, entryX: 1, entryY: 0.5, points: [[585, 2421], [585, 2600], [370, 2600]] });
edge('eReviseChangedYes', 'reviseChanged', 'revisionMerge', { exitX: 0, exitY: 0.5, entryX: 0.5, entryY: 1, points: [[230, 2600], [10, 2600], [10, 835], [105, 835]], label: '[Revise]', labelX: 20, labelY: 2475, labelW: 130 });
edge('eReviseChangedNo', 'reviseChanged', 'changedCancelFinal', { label: '[Cancel]', labelX: 310, labelY: 2690, labelW: 130 });

// Checkout evidence and user approval.
edge('eCheckoutVerify', 'createCheckoutEvidence', 'verifyCheckout');
edge('eCheckoutDecision', 'verifyCheckout', 'checkoutValid');
edge('eCheckoutInvalid', 'checkoutValid', 'checkoutReject', { exitX: 0, exitY: 0.5, entryX: 0.5, entryY: 0, points: [[1430, 2780], [930, 2780], [930, 2860], [780, 2860]], label: '[Invalid / Expired / Altered]', labelX: 1030, labelY: 2745, labelW: 250 });
edge('eCheckoutRejectAudit', 'checkoutReject', 'checkoutAudit', { points: [[780, 3050], [2700, 3050]] });
edge('eCheckoutAuditFinal', 'checkoutAudit', 'checkoutFinal');
edge('eCheckoutValid', 'checkoutValid', 'displayTerms', { label: '[Valid]', labelX: 1765, labelY: 2860, labelW: 120 });
edge('eTermsApprove', 'displayTerms', 'approvePurchase', { points: [[1740, 3010], [300, 3010]] });
edge('eReject', 'approvePurchase', 'recordUserReject', { exitX: 1, exitY: 0.5, entryX: 0.5, entryY: 0, points: [[370, 3130], [1740, 3130], [1740, 3210]], label: '[Rejected]', labelX: 500, labelY: 3100, labelW: 150 });
edge('eUserRejectAudit', 'recordUserReject', 'approvalAudit', { exitX: 1, exitY: 0.5, entryX: 0.5, entryY: 0, points: [[1940, 3281], [1940, 3450], [2700, 3450]] });
edge('eApprovalAuditFinal', 'approvalAudit', 'approvalFinal');
edge('eApproved', 'approvePurchase', 'createPaymentEvidence', { exitX: 0.5, exitY: 1, entryX: 0, entryY: 0.5, points: [[300, 3360], [1565, 3360], [1565, 3431]], label: '[Approved]', labelX: 435, labelY: 3328, labelW: 150 });

// Payment evidence and bank checks.
edge('ePaymentEvidenceVerify', 'createPaymentEvidence', 'verifyPayment');
edge('ePaymentDecision', 'verifyPayment', 'paymentEvidenceValid');
edge('ePaymentInvalid', 'paymentEvidenceValid', 'paymentReject', { exitX: 0, exitY: 0.5, entryX: 0.5, entryY: 0, points: [[2150, 3790], [940, 3790], [940, 3870], [780, 3870]], label: '[Invalid / Expired / Altered]', labelX: 1500, labelY: 3758, labelW: 260 });
edge('ePaymentRejectAudit', 'paymentReject', 'paymentAudit', { points: [[780, 4060], [2700, 4060]] });
edge('ePaymentAuditFinal', 'paymentAudit', 'paymentFinal');
edge('ePaymentValid', 'paymentEvidenceValid', 'bankChecks', { label: '[Valid]', labelX: 2245, labelY: 3870, labelW: 120 });
edge('eBankChecksFunds', 'bankChecks', 'fundsSufficient');
edge('eFundsNo', 'fundsSufficient', 'recordDecline', { exitX: 0, exitY: 0.5, entryX: 0.5, entryY: 0, points: [[2150, 4140], [2095, 4140], [2095, 4220]], label: '[Insufficient]', labelX: 1940, labelY: 4108, labelW: 170 });
edge('eFundsYes', 'fundsSufficient', 'recordApproval', { exitX: 1, exitY: 0.5, entryX: 0.5, entryY: 0, points: [[2290, 4140], [2345, 4140], [2345, 4220]], label: '[Sufficient]', labelX: 2350, labelY: 4108, labelW: 150 });
edge('eDeclineMerge', 'recordDecline', 'bankMerge', { entryX: 0, entryY: 0.5, points: [[2095, 4390], [2175, 4390], [2175, 4475]] });
edge('eApprovalMerge', 'recordApproval', 'bankMerge', { entryX: 1, entryY: 0.5, points: [[2345, 4390], [2265, 4390], [2265, 4475]] });

// Result handling and final display.
edge('eBankMergeResult', 'bankMerge', 'validateResult', { points: [[2220, 4575], [1260, 4575]] });
edge('eValidateStatus', 'validateResult', 'paymentStatus');
edge('eStatusApproved', 'paymentStatus', 'completeOrder', { label: '[Approved]', labelX: 1270, labelY: 4888, labelW: 150 });
edge('eStatusDeclined', 'paymentStatus', 'leaveIncomplete', { exitX: 0, exitY: 0.5, entryX: 0, entryY: 0.5, points: [[1190, 4810], [1075, 4810], [1075, 5101], [1095, 5101]], label: '[Declined]', labelX: 980, labelY: 4880, labelW: 140 });
edge('eCompleteMerge', 'completeOrder', 'resultMerge', { exitX: 0, exitY: 0.5, entryX: 0, entryY: 0.5, points: [[1095, 4964], [1035, 4964], [1035, 5265], [1215, 5265]] });
edge('eIncompleteMerge', 'leaveIncomplete', 'resultMerge', { exitX: 1, exitY: 0.5, entryX: 1, entryY: 0.5, points: [[1425, 5101], [1490, 5101], [1490, 5265], [1305, 5265]] });
edge('eResultAudit', 'resultMerge', 'correlateAudit', { exitX: 1, exitY: 0.5, entryX: 0.5, entryY: 0, points: [[1305, 5265], [2700, 5265], [2700, 5330]], label: '[Outcome]', labelX: 2360, labelY: 5235, labelW: 140 });
edge('eAuditDisplay', 'correlateAudit', 'displayFinalStatus', { points: [[2700, 5475], [780, 5475]] });
edge('eDisplayEnd', 'displayFinalStatus', 'end', { exitX: 0, exitY: 0.5, entryX: 1, entryY: 0.5, points: [[605, 5556], [480, 5556], [480, 5681], [321, 5681]] });

const xml = `<?xml version="1.0" encoding="UTF-8"?>
<mxfile host="app.diagrams.net" modified="2026-09-24T00:00:00.000Z" agent="Codex" version="24.7.17">
  <diagram id="agentpay-native-activity" name="Final Native Activity Diagram">
    <mxGraphModel dx="3000" dy="5750" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="3000" pageHeight="5750" math="0" shadow="0">
      <root>
        <mxCell id="0"/>
        <mxCell id="1" parent="0"/>
        ${cells.join('\n        ')}
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>`;

const outputDir = path.resolve(__dirname, '../../output/diagrams');
fs.mkdirSync(outputDir, { recursive: true });
const outputPath = path.join(outputDir, 'AgentPay_Nexus_Proposal_Based_Native_Activity_Diagram.drawio');
fs.writeFileSync(outputPath, xml, 'utf8');
console.log(outputPath);
