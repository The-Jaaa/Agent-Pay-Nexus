const fs = require('fs');
const path = require('path');
const zlib = require('zlib');

const outDir = path.join(__dirname, '..', 'output', 'diagrams');
const rawPath = path.join(outDir, 'AgentOps_Overall_UML_Component_Diagram.drawio');
const compressedPath = path.join(outDir, 'AgentOps_Overall_UML_Component_Diagram_Compressed.drawio');

const cells = [];

function esc(value) {
  return String(value)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

function vertex(id, value, style, x, y, w, h) {
  cells.push(`<mxCell id="${id}" value="${esc(value)}" style="${style}" vertex="1" parent="1"><mxGeometry x="${x}" y="${y}" width="${w}" height="${h}" as="geometry"/></mxCell>`);
}

function edge(id, source, target, anchors, points = []) {
  const pointXml = points.length
    ? `<Array as="points">${points.map(([x, y]) => `<mxPoint x="${x}" y="${y}"/>`).join('')}</Array>`
    : '';
  const style = [
    'edgeStyle=orthogonalEdgeStyle',
    'rounded=0',
    'orthogonalLoop=1',
    'jettySize=auto',
    'html=1',
    'strokeColor=#334155',
    'strokeWidth=2',
    'dashed=1',
    'dashPattern=8 6',
    'endArrow=open',
    'endFill=0',
    'endSize=10',
    ...anchors,
  ].join(';') + ';';
  cells.push(`<mxCell id="${id}" value="" style="${style}" edge="1" parent="1" source="${source}" target="${target}"><mxGeometry relative="1" as="geometry">${pointXml}</mxGeometry></mxCell>`);
}

function label(id, value, x, y, w, h = 42) {
  vertex(
    id,
    value,
    'text;html=1;strokeColor=none;fillColor=#FFFFFF;opacity=92;align=center;verticalAlign=middle;whiteSpace=wrap;rounded=1;fontSize=12;fontFamily=Arial;fontColor=#334155;spacing=4;',
    x, y, w, h,
  );
}

function component(id, name, lines, provides, x, y, w, h, fill = '#FFFFFF') {
  const body = [
    '<<component>>',
    `<b>${name}</b>`,
    '',
    ...lines,
    '',
    `<b>Provides:</b> ${provides}`,
  ].join('<br>');
  vertex(
    id,
    body,
    `shape=component;whiteSpace=wrap;html=1;rounded=0;fillColor=${fill};strokeColor=#334155;strokeWidth=2;align=center;verticalAlign=middle;fontFamily=Arial;fontSize=13;fontColor=#1E293B;spacingTop=12;spacingBottom=10;spacingLeft=16;spacingRight=18;shadow=0;`,
    x, y, w, h,
  );
}

function database(id, name, lines, x, y, w, h, fill) {
  const body = [
    '<<database>>',
    `<b>${name}</b>`,
    '',
    ...lines,
  ].join('<br>');
  vertex(
    id,
    body,
    `shape=cylinder3;boundedLbl=1;whiteSpace=wrap;html=1;fillColor=${fill};strokeColor=#334155;strokeWidth=2;align=center;verticalAlign=middle;fontFamily=Arial;fontSize=13;fontColor=#1E293B;spacingTop=14;spacingBottom=10;spacingLeft=14;spacingRight=14;shadow=0;`,
    x, y, w, h,
  );
}

const boundaryStyle = 'swimlane;horizontal=1;startSize=58;rounded=0;whiteSpace=wrap;html=1;fillColor=#F8FAFC;swimlaneFillColor=#E8F1FA;strokeColor=#1E3A5F;strokeWidth=3;fontFamily=Arial;fontSize=22;fontStyle=1;fontColor=#0F172A;align=left;spacingLeft=18;verticalAlign=middle;shadow=0;';
vertex('title', '<b>AgentOps / AgentPay - Nexus - Overall UML Component Diagram</b>', 'text;html=1;strokeColor=none;fillColor=none;align=center;verticalAlign=middle;whiteSpace=wrap;fontFamily=Arial;fontSize=25;fontStyle=1;fontColor=#0F172A;', 360, 18, 2280, 48);
vertex('boundary', '<<system>> AgentOps', boundaryStyle, 260, 90, 2480, 1460);
vertex('protocolNote', 'Versioned REST/JSON, A2A and MCP interactions; WebSockets/SSE stream request, approval, payment and audit status.', 'text;html=1;strokeColor=none;fillColor=none;align=right;verticalAlign=middle;whiteSpace=wrap;fontFamily=Arial;fontSize=12;fontColor=#475569;', 1050, 103, 1620, 42);

component('identity', 'Identity & Access Control', [
  'Mock identities and roles',
  'OIDC/OAuth 2.0, JWT and RBAC',
  'Least-privilege authorization',
], 'IIdentityService', 350, 200, 300, 180, '#F5F3FF');

component('webClient', 'Web Client', [
  'Chat, approval, account and admin views',
  'Displays exact terms and clear errors',
  'Streams end-to-end progress',
], 'User Interface', 350, 520, 300, 210, '#EFF6FF');

component('shoppingAgent', 'Conversational Shopping Agent', [
  'Captures intent and constraints',
  'Orchestrates the purchase workflow',
  'Streams session and transaction status',
], 'IShoppingService', 750, 500, 340, 240, '#ECFDF5');

component('merchant', 'Merchant & Cart Service', [
  'Catalogue search, price and stock checks',
  'Creates signed checkout evidence',
  'Completes orders after valid payment',
], 'IMerchantService, IOrderService', 1200, 500, 350, 250, '#FFF7ED');

component('wallet', 'Secure Wallet & AP2 Mandates', [
  'Trusted review and explicit approval',
  'Creates and signs payment evidence',
  'Verifies mandates and checkout binding',
], 'IWalletService', 750, 840, 340, 250, '#FDF2F8');

component('bank', 'Mock Bank & Payment Service', [
  'Verifies payment mandate and identity',
  'Checks balance, limits and idempotency',
  'Records one decision, ledger and receipt',
], 'IPaymentService', 1200, 840, 360, 260, '#FEFCE8');

component('audit', 'Audit & Monitoring Service', [
  'Collects structured component events',
  'Correlates trace and transaction IDs',
  'Provides search, timelines and health',
], 'IAuditService', 1800, 470, 360, 250, '#F0FDFA');

database('transactionStore', 'PostgreSQL Transaction Store', [
  'Sessions, catalogue, carts and inventory',
  'Approvals, evidence metadata and orders',
  'Mock accounts, balances, ledger and receipts',
], 750, 1240, 810, 190, '#F8FAFC');

database('auditStore', 'Append-only Audit Event Store', [
  'Immutable trace, actor, action, time and outcome records',
], 2300, 880, 360, 170, '#F8FAFC');

vertex('user', '<b>User</b><br><<actor>>', 'shape=umlActor;verticalLabelPosition=bottom;verticalAlign=top;html=1;fillColor=#FFFFFF;strokeColor=#334155;strokeWidth=2;fontFamily=Arial;fontSize=15;fontStyle=1;fontColor=#0F172A;', 40, 550, 150, 160);
vertex('llm', '<<external system>><br><b>LLM Provider</b><br><br>Provider-neutral language-model access', 'rounded=0;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#64748B;strokeWidth=2;dashed=1;dashPattern=8 6;align=center;verticalAlign=middle;fontFamily=Arial;fontSize=13;fontColor=#1E293B;spacing=12;', 2850, 210, 250, 180);

edge('eUserWeb', 'user', 'webClient', ['exitX=1','exitY=0.5','entryX=0','entryY=0.5']);
label('lUserWeb', 'interacts', 200, 610, 130, 36);

edge('eWebIdentity', 'webClient', 'identity', ['exitX=0.5','exitY=0','entryX=0.5','entryY=1']);
label('lWebIdentity', 'authenticate / authorize', 505, 430, 185, 40);

edge('eWebAgent', 'webClient', 'shoppingAgent', ['exitX=1','exitY=0.45','entryX=0','entryY=0.45']);
label('lWebAgent', '<<uses>><br>IShoppingService', 652, 630, 96, 70);

edge('eAgentMerchant', 'shoppingAgent', 'merchant', ['exitX=1','exitY=0.42','entryX=0','entryY=0.42']);
label('lAgentMerchant', '<<uses>><br>IMerchantService', 1092, 615, 106, 58);

edge('eAgentWallet', 'shoppingAgent', 'wallet', ['exitX=0.5','exitY=1','entryX=0.5','entryY=0']);
label('lAgentWallet', '<<uses>> IWalletService<br>review + approval', 930, 755, 190, 58);

edge('eWalletMerchant', 'wallet', 'merchant', ['exitX=1','exitY=0.25','entryX=0.5','entryY=1'], [[1125, 903], [1125, 805], [1375, 805]]);
label('lWalletMerchant', '<<uses>> IOrderService<br>payment confirmation', 1160, 752, 205, 48);

edge('eWalletBank', 'wallet', 'bank', ['exitX=1','exitY=0.4','entryX=0','entryY=0.4']);
label('lWalletBank', '<<uses>><br>IPaymentService', 1093, 880, 105, 58);

edge('eAgentLlm', 'shoppingAgent', 'llm', ['exitX=0.76','exitY=0','entryX=0','entryY=0.5'], [[1010, 165], [2775, 165], [2775, 300]]);
label('lAgentLlm', '<<uses>> ILLMAdapter - interpret intent', 1880, 125, 310, 38);

edge('eIdentityAudit', 'identity', 'audit', ['exitX=1','exitY=0.5','entryX=0','entryY=0.28'], [[1700, 290], [1700, 540]]);
label('lIdentityAudit', 'authentication events', 850, 250, 210, 38);

edge('eAgentAudit', 'shoppingAgent', 'audit', ['exitX=0.38','exitY=0','entryX=0','entryY=0.36'], [[880, 430], [1720, 430], [1720, 560]]);
label('lAgentAudit', 'session and orchestration events', 1180, 388, 250, 36);

edge('eMerchantAudit', 'merchant', 'audit', ['exitX=1','exitY=0.4','entryX=0','entryY=0.52']);
label('lMerchantAudit', '<<uses>> IAuditService', 1570, 608, 215, 38);

edge('eWalletAudit', 'wallet', 'audit', ['exitX=1','exitY=0.68','entryX=0','entryY=0.84'], [[1160, 1010], [1160, 825], [1700, 825], [1700, 680]]);
label('lWalletAudit', 'approval and mandate events', 1370, 782, 230, 38);

edge('eBankAudit', 'bank', 'audit', ['exitX=1','exitY=0.35','entryX=0','entryY=0.68'], [[1740, 930], [1740, 640]]);
label('lBankAudit', 'payment and ledger events', 1570, 890, 205, 38);

edge('eAuditStore', 'audit', 'auditStore', ['exitX=1','exitY=0.88','entryX=0','entryY=0.5'], [[2250, 690], [2250, 965]]);
label('lAuditStore', 'append-only writes / timeline reads', 2260, 760, 250, 58);

edge('eAgentDb', 'shoppingAgent', 'transactionStore', ['exitX=0','exitY=0.75','entryX=0','entryY=0.42'], [[700, 680], [700, 1320]]);
label('lAgentDb', 'sessions / intent', 555, 1090, 135, 38);

edge('eMerchantDb', 'merchant', 'transactionStore', ['exitX=1','exitY=0.92','entryX=1','entryY=0.62'], [[2210, 730], [2210, 1360], [1560, 1360]]);
label('lMerchantDb', 'catalogue / carts / orders', 1990, 1195, 215, 38);

edge('eWalletDb', 'wallet', 'transactionStore', ['exitX=0.38','exitY=1','entryX=0.16','entryY=0']);
label('lWalletDb', 'approvals / evidence', 885, 1140, 165, 38);

edge('eBankDb', 'bank', 'transactionStore', ['exitX=0.45','exitY=1','entryX=0.75','entryY=0']);
label('lBankDb', 'accounts / ledger / receipts', 1370, 1140, 205, 38);

vertex('legend', '<b>Notation</b><br>Dashed open-arrow dependency: source requires a capability provided by the target.<br>Named interfaces identify the service contract; databases show architecturally significant persistence.', 'rounded=1;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#94A3B8;strokeWidth=1;dashed=1;align=left;verticalAlign=middle;fontFamily=Arial;fontSize=12;fontColor=#475569;spacing=10;', 270, 1430, 430, 100);

const graphXml = `<mxGraphModel dx="3200" dy="1700" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="3200" pageHeight="1700" math="0" shadow="0"><root><mxCell id="0"/><mxCell id="1" parent="0"/>${cells.join('')}</root></mxGraphModel>`;
const rawMxfile = `<?xml version="1.0" encoding="UTF-8"?>\n<mxfile host="app.diagrams.net" modified="2026-09-25T00:00:00.000Z" agent="Codex" version="24.7.17"><diagram id="agentops-overall-component" name="AgentOps Overall UML Component Diagram">${graphXml}</diagram></mxfile>`;
const compressed = zlib.deflateRawSync(Buffer.from(encodeURIComponent(graphXml), 'utf8')).toString('base64');
const compressedMxfile = `<?xml version="1.0" encoding="UTF-8"?>\n<mxfile host="app.diagrams.net" modified="2026-09-25T00:00:00.000Z" agent="Codex" version="24.7.17"><diagram id="agentops-overall-component" name="AgentOps Overall UML Component Diagram">${compressed}</diagram></mxfile>`;

fs.mkdirSync(outDir, { recursive: true });
fs.writeFileSync(rawPath, rawMxfile, 'utf8');
fs.writeFileSync(compressedPath, compressedMxfile, 'utf8');
console.log(rawPath);
console.log(compressedPath);
