const fs = require('fs');
const path = require('path');
const zlib = require('zlib');

const outputDir = path.resolve(__dirname, '../../output/diagrams');
fs.mkdirSync(outputDir, { recursive: true });

const W = 1700;
const H = 1380;
const cells = [];
let counter = 0;

function nextId(prefix = 'c') {
  counter += 1;
  return `${prefix}${counter}`;
}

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

function state(id, label, x, y, w = 300, h = 78, kind = 'main') {
  const palette = {
    main: ['#EAF3FF', '#2563EB', '#0F172A'],
    success: ['#E8F7EE', '#238636', '#14532D'],
    failure: ['#FFF0F3', '#BE3455', '#7F1D1D'],
    pending: ['#FFF7DB', '#D39A18', '#713F12'],
  }[kind];
  const style = [
    'rounded=1', 'arcSize=18', 'whiteSpace=wrap', 'html=1',
    'align=center', 'verticalAlign=middle', 'spacing=14',
    `fillColor=${palette[0]}`, `strokeColor=${palette[1]}`, 'strokeWidth=2.5',
    'fontSize=20', 'fontFamily=Arial', 'fontStyle=1', `fontColor=${palette[2]}`,
  ].join(';') + ';';
  vertex(id, label, style, x, y, w, h);
}

function initial(id, x, y, size = 30) {
  vertex(id, '', 'ellipse;aspect=fixed;whiteSpace=wrap;html=1;fillColor=#0F172A;strokeColor=#0F172A;strokeWidth=2;', x, y, size, size);
}

function finalNode(id, x, y, size = 42) {
  vertex(id, '', 'ellipse;aspect=fixed;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#0F172A;strokeWidth=2.5;', x, y, size, size);
  const inset = 8;
  vertex(`${id}Inner`, '', 'ellipse;aspect=fixed;whiteSpace=wrap;html=1;fillColor=#0F172A;strokeColor=#0F172A;strokeWidth=1;', x + inset, y + inset, size - (2 * inset), size - (2 * inset));
}

function choice(id, x, y, size = 58) {
  vertex(id, '', 'rhombus;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#334155;strokeWidth=2.5;', x, y, size, size);
}

function label(value, x, y, w = 300, h = 34, options = {}) {
  const style = [
    'text', 'html=1', 'strokeColor=none', `fillColor=${options.fill || '#FFFFFF'}`,
    'align=center', 'verticalAlign=middle', 'whiteSpace=wrap', 'rounded=1',
    `fontSize=${options.size || 15}`, 'fontFamily=Arial',
    `fontStyle=${options.bold ? 1 : 0}`, `fontColor=${options.color || '#334155'}`, 'spacing=4',
  ].join(';') + ';';
  vertex(nextId('label'), value, style, x, y, w, h);
}

function note(id, value, x, y, w, h) {
  const style = 'shape=note;whiteSpace=wrap;html=1;backgroundOutline=1;size=18;fillColor=#FFF8E1;strokeColor=#C58A12;strokeWidth=2;fontSize=15;fontFamily=Arial;fontColor=#713F12;align=left;verticalAlign=middle;spacing=14;';
  vertex(id, value, style, x, y, w, h);
}

function edge(id, source, target, options = {}) {
  const style = [
    'edgeStyle=orthogonalEdgeStyle', 'rounded=0', 'orthogonalLoop=1', 'jettySize=auto', 'html=1',
    'strokeColor=#334155', 'strokeWidth=2.2', 'endArrow=block', 'endFill=1', 'endSize=7',
    `exitX=${options.exitX ?? 0.5}`, `exitY=${options.exitY ?? 1}`,
    `entryX=${options.entryX ?? 0.5}`, `entryY=${options.entryY ?? 0}`,
    'exitDx=0', 'exitDy=0', 'entryDx=0', 'entryDy=0',
  ].join(';') + ';';
  const points = options.points?.length
    ? `<Array as="points">${options.points.map(([x, y]) => `<mxPoint x="${x}" y="${y}"/>`).join('')}</Array>`
    : '';
  cells.push(`<mxCell id="${id}" value="" style="${style}" edge="1" parent="1" source="${source}" target="${target}"><mxGeometry relative="1" as="geometry">${points}</mxGeometry></mxCell>`);
  if (options.label) {
    label(options.label, options.labelX, options.labelY, options.labelW || 310, options.labelH || 34, {
      size: options.labelSize || 15,
      color: options.labelColor || '#334155',
      fill: options.labelFill || '#FFFFFF',
      bold: options.labelBold || false,
    });
  }
}

// Title block.
vertex('title', 'AgentOps - UML State Diagram', 'text;html=1;strokeColor=none;fillColor=none;align=center;verticalAlign=middle;whiteSpace=wrap;fontSize=30;fontFamily=Arial;fontStyle=1;fontColor=#0F172A;', 380, 24, 940, 46);
vertex('subtitle', 'State machine for PaymentTransaction', 'text;html=1;strokeColor=none;fillColor=none;align=center;verticalAlign=middle;whiteSpace=wrap;fontSize=19;fontFamily=Arial;fontColor=#475569;', 470, 72, 760, 34);
vertex('scope', 'Proposal and existing UML consistency model', 'text;html=1;strokeColor=none;fillColor=none;align=center;verticalAlign=middle;whiteSpace=wrap;fontSize=14;fontFamily=Arial;fontColor=#64748B;', 530, 105, 640, 28);

// Main lifecycle.
initial('start', 835, 150);
state('created', 'Created', 700, 215);
state('verifying', 'Verifying Mandate', 700, 345);
choice('mandateChoice', 821, 480);
state('awaitingAuthorization', 'Ready for Authorization', 700, 585);
state('processing', 'Processing', 700, 720);
choice('decisionChoice', 821, 855);
state('authorized', 'Authorized', 700, 960, 300, 78, 'success');
state('completed', 'Completed', 700, 1095, 300, 78, 'success');
finalNode('successFinal', 829, 1230);

// Failure and alternative states.
state('rejected', 'Rejected', 130, 520, 300, 78, 'failure');
finalNode('rejectedFinal', 259, 670);
state('declined', 'Declined', 130, 915, 300, 78, 'failure');
finalNode('declinedFinal', 259, 1070);
state('pending', 'Pending', 1270, 915, 300, 78, 'pending');
finalNode('pendingFinal', 1399, 1070);

// Explanatory notes.
note('objectNote', 'Modeled object: PaymentTransaction\n\nThe state machine begins only after the Wallet has produced a signed Payment Mandate and the Mock Bank accepts a new transaction request.', 1185, 165, 395, 175);
note('idempotencyNote', 'Idempotency rule\n\nBefore a new PaymentTransaction lifecycle begins, the Mock Bank checks the idempotency key. A duplicate request returns the stored result and creates no second transaction, ledger entry, or order completion.', 1185, 390, 395, 215);
note('terminalNote', 'Terminal outcomes\n\nCompleted is the successful terminal state. Rejected, Declined and Pending terminate the current transaction attempt. The proposal does not define a retry transition, so none is invented.', 1185, 665, 395, 195);

// Main transitions.
edge('eStartCreated', 'start', 'created', {
  label: 'create(paymentMandate, idempotencyKey)', labelX: 875, labelY: 173, labelW: 350,
});
edge('eCreatedVerify', 'created', 'verifying', {
  label: 'submitForAuthorization()', labelX: 865, labelY: 298, labelW: 280,
});
edge('eVerifyChoice', 'verifying', 'mandateChoice', {
  label: 'verifyMandate()', labelX: 875, labelY: 430, labelW: 210,
});
edge('eChoiceReady', 'mandateChoice', 'awaitingAuthorization', {
  label: '[signature, expiry, identity and checkout binding valid]',
  labelX: 835, labelY: 538, labelW: 480, labelSize: 14,
});
edge('eReadyProcessing', 'awaitingAuthorization', 'processing', {
  label: 'authorize()', labelX: 875, labelY: 672, labelW: 160,
});
edge('eProcessingChoice', 'processing', 'decisionChoice', {
  label: 'checkAccountBalanceAndLimits()', labelX: 875, labelY: 805, labelW: 340,
});
edge('eChoiceAuthorized', 'decisionChoice', 'authorized', {
  label: '[account active, balance sufficient and limits satisfied] / recordDecision()',
  labelX: 835, labelY: 915, labelW: 540, labelSize: 14,
});
edge('eAuthorizedCompleted', 'authorized', 'completed', {
  label: 'recordLedgerEntry() / generateReceipt()', labelX: 865, labelY: 1042, labelW: 400,
});
edge('eCompletedFinal', 'completed', 'successFinal', {
  label: 'paymentApproved(receipt)', labelX: 875, labelY: 1187, labelW: 270,
});

// Alternative transitions with independent orthogonal routes.
edge('eChoiceRejected', 'mandateChoice', 'rejected', {
  exitX: 0, exitY: 0.5, entryX: 1, entryY: 0.5,
  points: [[650, 509], [650, 559], [430, 559]],
  label: '[invalid, altered, expired, unauthorized or unbound] / recordRejection()',
  labelX: 395, labelY: 473, labelW: 390, labelH: 52, labelSize: 13,
});
edge('eRejectedFinal', 'rejected', 'rejectedFinal', {
  label: 'mandateRejected(code, reason)', labelX: 300, labelY: 620, labelW: 310,
});

edge('eChoiceDeclined', 'decisionChoice', 'declined', {
  exitX: 0, exitY: 0.5, entryX: 1, entryY: 0.5,
  points: [[650, 884], [650, 954], [430, 954]],
  label: '[account inactive, insufficient funds or limit exceeded] / decline(reason)',
  labelX: 395, labelY: 858, labelW: 430, labelH: 52, labelSize: 13,
});
edge('eDeclinedFinal', 'declined', 'declinedFinal', {
  label: 'paymentRejected(code, reason)', labelX: 300, labelY: 1018, labelW: 320,
});

edge('eChoicePending', 'decisionChoice', 'pending', {
  exitX: 1, exitY: 0.5, entryX: 0, entryY: 0.5,
  points: [[1050, 884], [1050, 954], [1270, 954]],
  label: '[decision unavailable] / returnPending()',
  labelX: 1015, labelY: 858, labelW: 300, labelH: 42, labelSize: 14,
});
edge('ePendingFinal', 'pending', 'pendingFinal', {
  label: 'pendingStatusReturned()', labelX: 1280, labelY: 1018, labelW: 300,
});

// Compact legend.
vertex('legend', 'Notation: filled circle = initial pseudostate | rounded rectangle = state | diamond = choice | bullseye = final state | label = event [guard] / action', 'rounded=1;arcSize=12;whiteSpace=wrap;html=1;align=center;verticalAlign=middle;spacing=12;fillColor=#F8FAFC;strokeColor=#94A3B8;strokeWidth=1.5;fontSize=14;fontFamily=Arial;fontColor=#475569;', 120, 1295, 1460, 54);

const graph = `<mxGraphModel dx="${W}" dy="${H}" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="${W}" pageHeight="${H}" math="0" shadow="0"><root><mxCell id="0"/><mxCell id="1" parent="0"/>${cells.join('')}</root></mxGraphModel>`;

const plain = `<?xml version="1.0" encoding="UTF-8"?>\n<mxfile host="app.diagrams.net" modified="2026-09-26T00:00:00.000Z" agent="Codex" version="24.7.17" type="device"><diagram id="agentops-state-diagram" name="PaymentTransaction State Machine">${graph}</diagram></mxfile>\n`;

const payload = zlib.deflateRawSync(Buffer.from(encodeURIComponent(graph), 'utf8')).toString('base64');
const compressed = `<?xml version="1.0" encoding="UTF-8"?>\n<mxfile host="app.diagrams.net" modified="2026-09-26T00:00:00.000Z" agent="Codex" version="24.7.17" type="device"><diagram id="agentops-state-diagram" name="PaymentTransaction State Machine">${payload}</diagram></mxfile>\n`;

const plainPath = path.join(outputDir, 'AgentOps_UML_State_Diagram.drawio');
const compressedPath = path.join(outputDir, 'AgentOps_UML_State_Diagram_Compressed.drawio');
fs.writeFileSync(plainPath, plain, 'utf8');
fs.writeFileSync(compressedPath, compressed, 'utf8');
console.log(plainPath);
console.log(compressedPath);
