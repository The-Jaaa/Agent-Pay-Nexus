const fs = require('fs');
const path = require('path');

const W = 3000;
const H = 6130;
const laneWidth = 480;
const laneX = [60, 540, 1020, 1500, 1980, 2460];
const laneNames = [
  'User',
  'Shopping Agent',
  'Merchant & Cart',
  'Secure Wallet & AP2 Mandates',
  'Mock Bank & Payment',
  'Audit & Monitoring',
];

const background = [];
const shapes = [];
const flows = [];
const overlays = [];
const nodes = new Map();

function esc(value) {
  return String(value)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;');
}

function wrap(text, max = 31) {
  if (Array.isArray(text)) return text;
  const words = String(text).split(/\s+/);
  const lines = [];
  let current = '';
  for (const word of words) {
    if (!current) current = word;
    else if (`${current} ${word}`.length <= max) current += ` ${word}`;
    else {
      lines.push(current);
      current = word;
    }
  }
  if (current) lines.push(current);
  return lines;
}

function textBlock(target, cx, cy, text, options = {}) {
  const lines = Array.isArray(text) ? text : wrap(text, options.max || 31);
  const lineHeight = options.lineHeight || 23;
  const baselineAdjust = options.baselineAdjust || 6;
  const startY = cy - ((lines.length - 1) * lineHeight) / 2 + baselineAdjust;
  target.push(`<text class="${options.className || 'nodeText'}" x="${cx}" y="${startY}" text-anchor="middle">`);
  lines.forEach((line, index) => {
    target.push(`<tspan x="${cx}" dy="${index === 0 ? 0 : lineHeight}">${esc(line)}</tspan>`);
  });
  target.push('</text>');
  return lines;
}

function laneCenter(lane) {
  return laneX[lane] + laneWidth / 2;
}

function action(id, lane, y, label, options = {}) {
  const w = options.w || 350;
  const cx = options.cx || laneCenter(lane);
  const lines = wrap(label, options.max || 31);
  const lineHeight = options.lineHeight || 23;
  const h = options.h || Math.max(80, lines.length * lineHeight + 34);
  const x = cx - w / 2;
  shapes.push(`<rect class="action" x="${x}" y="${y}" width="${w}" height="${h}" rx="18"/>`);
  textBlock(shapes, cx, y + h / 2, lines, {
    className: options.className || 'nodeText',
    lineHeight,
  });
  nodes.set(id, { id, type: 'action', x, y, w, h, cx, cy: y + h / 2, lane });
}

function decision(id, lane, y, label, options = {}) {
  const size = options.size || 140;
  const cx = options.cx || laneCenter(lane);
  const cy = y + size / 2;
  shapes.push(`<polygon class="decision" points="${cx},${y} ${cx + size / 2},${cy} ${cx},${y + size} ${cx - size / 2},${cy}"/>`);
  textBlock(shapes, cx, cy, wrap(label, options.max || 13), {
    className: 'decisionText',
    lineHeight: options.lineHeight || 18,
    baselineAdjust: 5,
  });
  nodes.set(id, { id, type: 'decision', x: cx - size / 2, y, w: size, h: size, cx, cy, lane });
}

function initial(id, lane, y) {
  const cx = laneCenter(lane);
  shapes.push(`<circle class="initial" cx="${cx}" cy="${y}" r="16"/>`);
  nodes.set(id, { id, type: 'initial', x: cx - 16, y: y - 16, w: 32, h: 32, cx, cy: y, lane });
}

function finalNode(id, lane, y, options = {}) {
  const cx = options.cx || laneCenter(lane);
  shapes.push(`<circle class="finalOuter" cx="${cx}" cy="${y}" r="20"/>`);
  shapes.push(`<circle class="finalInner" cx="${cx}" cy="${y}" r="11"/>`);
  nodes.set(id, { id, type: 'final', x: cx - 20, y: y - 20, w: 40, h: 40, cx, cy: y, lane });
}

function note(x, y, w, h, label) {
  const fold = 26;
  shapes.push(`<path class="note" d="M${x},${y} H${x + w - fold} L${x + w},${y + fold} V${y + h} H${x} Z"/>`);
  shapes.push(`<path class="noteFold" d="M${x + w - fold},${y} V${y + fold} H${x + w}"/>`);
  textBlock(shapes, x + w / 2, y + h / 2, label, {
    className: 'noteText',
    lineHeight: 21,
  });
}

function point(node, side) {
  if (side === 'top') return [node.cx, node.y];
  if (side === 'bottom') return [node.cx, node.y + node.h];
  if (side === 'left') return [node.x, node.cy];
  return [node.x + node.w, node.cy];
}

function guardLabel(label, x, y) {
  const width = Math.max(72, label.length * 9.5 + 24);
  overlays.push(`<rect class="guardBackground" x="${x - width / 2}" y="${y - 18}" width="${width}" height="28" rx="7"/>`);
  overlays.push(`<text class="guard" x="${x}" y="${y + 3}" text-anchor="middle">${esc(label)}</text>`);
}

function connector(fromId, toId, options = {}) {
  const source = nodes.get(fromId);
  const target = nodes.get(toId);
  if (!source || !target) throw new Error(`Unknown connector endpoint: ${fromId} -> ${toId}`);
  const fromSide = options.from || 'bottom';
  const toSide = options.to || 'top';
  const [sx, sy] = point(source, fromSide);
  const [tx, ty] = point(target, toSide);
  let points;
  if (options.points) {
    points = [[sx, sy], ...options.points, [tx, ty]];
  } else if (sx === tx || sy === ty) {
    points = [[sx, sy], [tx,ty]];
  } else if (fromSide === 'bottom' && toSide === 'top') {
    const midY = options.midY || Math.round((sy + ty) / 2);
    points = [[sx, sy], [sx, midY], [tx, midY], [tx, ty]];
  } else {
    const midX = options.midX || Math.round((sx + tx) / 2);
    points = [[sx, sy], [midX, sy], [midX, ty], [tx, ty]];
  }
  flows.push(`<polyline class="flow" points="${points.map(([x, y]) => `${x},${y}`).join(' ')}" marker-end="url(#arrow)"/>`);
  if (options.label) guardLabel(options.label, options.labelX, options.labelY);
}

// Equal-width lanes and headings.
background.push(`<rect width="${W}" height="${H}" fill="white"/>`);
background.push(`<text class="title" x="${W / 2}" y="52" text-anchor="middle">AgentPay - Nexus - Proposed End-to-End Purchase Activity</text>`);
background.push(`<text class="subtitle" x="${W / 2}" y="88" text-anchor="middle">Proposal-based design (pre-implementation)</text>`);
laneNames.forEach((name, lane) => {
  const className = lane % 2 === 0 ? 'lane' : 'laneAlt';
  background.push(`<rect class="${className}" x="${laneX[lane]}" y="140" width="${laneWidth}" height="5930"/>`);
  background.push(`<rect class="laneHead" x="${laneX[lane]}" y="140" width="${laneWidth}" height="90"/>`);
  textBlock(background, laneCenter(lane), 185, wrap(name, 28), {
    className: 'laneText',
    lineHeight: 24,
  });
});

note(2505, 275, 390, 145, [
  'Each component emits actor, timestamp,',
  'trace ID, transaction ID, action, and',
  'outcome for critical transitions.',
]);

// Authentication and request entry.
initial('start', 0, 290);
action('signin', 0, 340, 'Sign in with mock identity');
action('authn', 1, 475, 'Validate identity & role');
decision('authd', 1, 610, 'Authorized?');
action('unauth', 1, 810, 'Display unauthorized-access error');
finalNode('unauthFinal', 1, 945, { cx: 960 });
decision('revisionMerge', 0, 740, 'Merge', { size: 70, cx: 100, max: 10 });
action('request', 0, 810, 'Submit shopping request');

// Shopping and product selection.
action('intent', 1, 970, 'Record intent & constraints');
action('search', 2, 1110, 'Search product catalogue');
decision('available', 2, 1240, 'Product available?');
action('unavailable', 1, 1430, 'Show unavailable / changed terms');
decision('reviseUnavailable', 0, 1580, 'Revise request?');
finalNode('cancelUnavailable', 0, 1795);
action('select', 0, 1820, 'Select item & quantity');
action('validatePI', 2, 1970, 'Validate price & inventory');
decision('piValid', 2, 2110, 'Price & stock valid?');
action('changedTerms', 1, 2280, 'Show changed price / inventory');
decision('revisePrice', 0, 2430, 'Revise request?');
finalNode('cancelPrice', 0, 2620);
action('checkout', 2, 2280, 'Create & sign checkout evidence');

// Checkout evidence and user approval.
action('verifyCheckout', 3, 2450, 'Verify checkout schema, signature, expiry, identity & binding', { h: 106, max: 29 });
decision('checkoutValid', 3, 2610, 'Checkout evidence valid?');
action('checkoutReject', 1, 2790, 'Show checkout rejection / pending status');
action('checkoutAudit', 5, 2980, 'Record checkout verification outcome');
finalNode('checkoutFinal', 5, 3120);
action('terms', 3, 2790, 'Display exact checkout terms & constraints', { h: 92, max: 29 });
decision('approve', 0, 2960, 'Approve purchase?');
action('userReject', 3, 3140, 'Record user rejection');
action('rejectAudit', 5, 3380, 'Record approval outcome');
finalNode('rejectFinal', 5, 3510);
action('paymentEvidence', 3, 3290, 'Create & sign payment evidence');

// Payment verification and bank decision.
action('verifyPayment', 4, 3460, 'Verify payment evidence & checkout binding', { h: 92, max: 28 });
decision('paymentValid', 4, 3620, 'Payment evidence valid?');
action('paymentReject', 1, 3800, 'Show payment rejection / pending status');
action('paymentAudit', 5, 3990, 'Record payment verification outcome');
finalNode('paymentFinal', 5, 4130);
action('bankChecks', 4, 3800, 'Check account, balance, limits & idempotency', { h: 92, max: 29 });
decision('duplicate', 4, 3970, 'Duplicate request?');
action('prior', 4, 4140, 'Return prior result — no new ledger entry', { h: 92, max: 29 });
decision('funds', 4, 4300, 'Funds & limits sufficient?');
action('decline', 4, 4480, 'Record declined decision', { cx: 2095, w: 210, h: 92, max: 16, className: 'compactNodeText', lineHeight: 21 });
action('approveBank', 4, 4480, 'Record approval, ledger entry & receipt', { cx: 2345, w: 210, h: 92, max: 16, className: 'compactNodeText', lineHeight: 21 });
decision('bankMerge', 4, 4650, 'Merge');

// Merchant completion, audit correlation, and final display.
action('validateResult', 2, 4830, 'Validate payment result');
decision('status', 2, 4970, 'Payment status?');
action('completeOrder', 2, 5150, 'Complete order & update inventory', { w: 330, h: 88, max: 26 });
action('leaveIncomplete', 2, 5290, 'Leave order incomplete', { w: 330, h: 80 });
action('keepPending', 2, 5430, 'Keep order pending', { w: 330, h: 80 });
decision('resultMerge', 2, 5590, 'Merge');
action('auditFinal', 5, 5760, 'Correlate trace & transaction events; update timeline & health', { h: 106, max: 29 });
action('displayFinal', 1, 5920, 'Display confirmation, rejection, or pending status', { h: 92, max: 29 });
finalNode('end', 0, 6060);

// Authentication flow.
connector('start', 'signin');
connector('signin', 'authn');
connector('authn', 'authd');
connector('authd', 'unauth', { label: '[Unauthorized]', labelX: 895, labelY: 785 });
connector('unauth', 'unauthFinal', {
  from: 'right', to: 'top',
  points: [[980, 850], [980, 910], [960, 910]],
});
connector('authd', 'request', {
  from: 'left', to: 'top',
  points: [[650, 680], [650, 780], [300, 780]],
  label: '[Authorized]', labelX: 520, labelY: 760,
});
connector('revisionMerge', 'request', {
  from: 'right', to: 'left',
  points: [[150, 775], [150, 850]],
});

// Catalogue and selection flow.
connector('request', 'intent');
connector('intent', 'search');
connector('search', 'available');
connector('available', 'unavailable', {
  from: 'left', to: 'top',
  points: [[1010, 1310], [780, 1310], [780, 1400]],
  label: '[Unavailable]', labelX: 890, labelY: 1288,
});
connector('available', 'select', {
  from: 'bottom', to: 'right',
  points: [[1260, 1410], [500, 1410], [500, 1860]],
  label: '[Available]', labelX: 590, labelY: 1388,
});
connector('unavailable', 'reviseUnavailable', {
  from: 'left', to: 'right',
  points: [[585, 1470], [585, 1650], [370, 1650]],
});
connector('reviseUnavailable', 'revisionMerge', {
  from: 'left', to: 'left',
  points: [[230, 1650], [30, 1650], [30, 775]],
  label: '[Revise]', labelX: 92, labelY: 1550,
});
connector('reviseUnavailable', 'cancelUnavailable', {
  from: 'bottom', to: 'top',
  label: '[Cancel]', labelX: 390, labelY: 1768,
});
connector('select', 'validatePI', {
  from: 'bottom', to: 'top',
  points: [[300, 1940], [1260, 1940]],
});
connector('validatePI', 'piValid');
connector('piValid', 'changedTerms', {
  from: 'left', to: 'top',
  points: [[1190, 2180], [1000, 2180], [1000, 2250], [780, 2250]],
  label: '[Invalid]', labelX: 1080, labelY: 2158,
});
connector('piValid', 'checkout', {
  label: '[Valid]', labelX: 1350, labelY: 2260,
});
connector('changedTerms', 'revisePrice', {
  from: 'left', to: 'right',
  points: [[585, 2320], [585, 2500], [370, 2500]],
});
connector('revisePrice', 'revisionMerge', {
  from: 'left', to: 'bottom',
  points: [[230, 2500], [10, 2500], [10, 840], [100, 840]],
  label: '[Revise]', labelX: 90, labelY: 2400,
});
connector('revisePrice', 'cancelPrice', {
  from: 'bottom', to: 'top',
  label: '[Cancel]', labelX: 390, labelY: 2595,
});

// Checkout verification.
connector('checkout', 'verifyCheckout');
connector('verifyCheckout', 'checkoutValid');
connector('checkoutValid', 'checkoutReject', {
  from: 'left', to: 'top',
  points: [[1430, 2680], [930, 2680], [930, 2760], [780, 2760]],
  label: '[Invalid / Expired / Altered]', labelX: 1160, labelY: 2658,
});
connector('checkoutReject', 'checkoutAudit', {
  from: 'bottom', to: 'top',
  points: [[780, 2950], [2700, 2950]],
});
connector('checkoutAudit', 'checkoutFinal');
connector('checkoutValid', 'terms', {
  label: '[Valid]', labelX: 1830, labelY: 2770,
});
connector('terms', 'approve', { midY: 2910 });

// User approval branches.
connector('approve', 'userReject', {
  from: 'right', to: 'top',
  points: [[370, 3030], [1740, 3030], [1740, 3110]],
  label: '[Rejected]', labelX: 610, labelY: 3008,
});
connector('userReject', 'rejectAudit', {
  from: 'right', to: 'top',
  points: [[1940, 3180], [1940, 3350], [2700, 3350]],
});
connector('rejectAudit', 'rejectFinal');
connector('approve', 'paymentEvidence', {
  from: 'bottom', to: 'left',
  points: [[300, 3260], [1565, 3260], [1565, 3330]],
  label: '[Approved]', labelX: 520, labelY: 3238,
});

// Payment evidence and verification.
connector('paymentEvidence', 'verifyPayment');
connector('verifyPayment', 'paymentValid');
connector('paymentValid', 'paymentReject', {
  from: 'left', to: 'top',
  points: [[2150, 3690], [940, 3690], [940, 3770], [780, 3770]],
  label: '[Invalid / Expired / Altered]', labelX: 1630, labelY: 3668,
});
connector('paymentReject', 'paymentAudit', {
  from: 'bottom', to: 'top',
  points: [[780, 3960], [2700, 3960]],
});
connector('paymentAudit', 'paymentFinal');
connector('paymentValid', 'bankChecks', {
  label: '[Valid]', labelX: 2315, labelY: 3780,
});

// Bank decision paths.
connector('bankChecks', 'duplicate');
connector('duplicate', 'prior', {
  label: '[Duplicate]', labelX: 2325, labelY: 4120,
});
connector('duplicate', 'funds', {
  from: 'left', to: 'top',
  points: [[2150, 4040], [2015, 4040], [2015, 4265], [2220, 4265]],
  label: '[New request]', labelX: 2080, labelY: 4020,
});
connector('prior', 'bankMerge', {
  from: 'right', to: 'right',
  points: [[2420, 4186], [2440, 4186], [2440, 4720], [2290, 4720]],
  label: '[Prior result]', labelX: 2510, labelY: 4370,
});
connector('funds', 'decline', {
  from: 'bottom', to: 'top',
  points: [[2220, 4450], [2095, 4450]],
  label: '[Insufficient]', labelX: 2075, labelY: 4428,
});
connector('funds', 'approveBank', {
  from: 'bottom', to: 'top',
  points: [[2220, 4450], [2345, 4450]],
  label: '[Sufficient]', labelX: 2385, labelY: 4428,
});
connector('decline', 'bankMerge', {
  from: 'bottom', to: 'left',
  points: [[2095, 4610], [2150, 4610], [2150, 4720]],
});
connector('approveBank', 'bankMerge', {
  from: 'bottom', to: 'right',
  points: [[2345, 4610], [2290, 4610], [2290, 4720]],
});

// Result handling.
connector('bankMerge', 'validateResult', { midY: 4800 });
connector('validateResult', 'status');
connector('status', 'completeOrder', {
  label: '[Approved]', labelX: 1350, labelY: 5130,
});
connector('status', 'leaveIncomplete', {
  from: 'left', to: 'left',
  points: [[1190, 5040], [1075, 5040], [1075, 5330], [1095, 5330]],
  label: '[Declined]', labelX: 1055, labelY: 5120,
});
connector('status', 'keepPending', {
  from: 'right', to: 'right',
  points: [[1330, 5040], [1455, 5040], [1455, 5470], [1425, 5470]],
  label: '[Pending / Error]', labelX: 1515, labelY: 5205,
});
connector('completeOrder', 'resultMerge', {
  from: 'left', to: 'left',
  points: [[1095, 5194], [1035, 5194], [1035, 5660], [1190, 5660]],
});
connector('leaveIncomplete', 'resultMerge', {
  from: 'right', to: 'right',
  points: [[1425, 5330], [1490, 5330], [1490, 5660], [1330, 5660]],
});
connector('keepPending', 'resultMerge');
connector('resultMerge', 'auditFinal', {
  from: 'right', to: 'top',
  points: [[1330, 5660], [2700, 5660], [2700, 5730]],
  label: '[Outcome]', labelX: 2440, labelY: 5638,
});
connector('auditFinal', 'displayFinal', { midY: 5890 });
connector('displayFinal', 'end', {
  from: 'left', to: 'right',
  points: [[605, 5966], [480, 5966], [480, 6060], [320, 6060]],
});

const svg = [
  '<?xml version="1.0" encoding="UTF-8"?>',
  `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">`,
  `<defs>
    <marker id="arrow" markerWidth="12" markerHeight="10" refX="11" refY="5" orient="auto" markerUnits="strokeWidth">
      <path d="M0,0 L12,5 L0,10 Z" fill="#334155"/>
    </marker>
    <style>
      .title{font:700 36px Arial,sans-serif;fill:#0f172a}
      .subtitle{font:500 22px Arial,sans-serif;fill:#475569}
      .lane{fill:#f8fafc;stroke:#94a3b8;stroke-width:2.2}
      .laneAlt{fill:#f1f5f9;stroke:#94a3b8;stroke-width:2.2}
      .laneHead{fill:#17324d}
      .laneText{font:700 21px Arial,sans-serif;fill:#fff}
      .action{fill:#eaf3ff;stroke:#2563eb;stroke-width:3}
      .decision{fill:#fff0f6;stroke:#db2777;stroke-width:3}
      .nodeText{font:600 18px Arial,sans-serif;fill:#0f172a}
      .compactNodeText{font:600 16px Arial,sans-serif;fill:#0f172a}
      .decisionText{font:700 15px Arial,sans-serif;fill:#831843}
      .initial{fill:#0f172a}
      .finalOuter{fill:#fff;stroke:#0f172a;stroke-width:4}
      .finalInner{fill:#0f172a}
      .flow{fill:none;stroke:#334155;stroke-width:3;stroke-linejoin:miter;stroke-linecap:square}
      .guardBackground{fill:#fff;stroke:#fecdd3;stroke-width:1}
      .guard{font:700 16px Arial,sans-serif;fill:#9d174d}
      .note{fill:#fff7d6;stroke:#b45309;stroke-width:2.5}
      .noteFold{fill:none;stroke:#b45309;stroke-width:2.5}
      .noteText{font:600 16px Arial,sans-serif;fill:#78350f}
    </style>
  </defs>`,
  ...background,
  ...shapes,
  ...flows,
  ...overlays,
  '</svg>',
].join('\n');

const outDir = path.resolve(__dirname, '../../output/diagrams');
fs.mkdirSync(outDir, { recursive: true });
const outputPath = path.join(outDir, 'AgentPay_Nexus_Proposed_UML_Activity_Diagram_Clean.svg');
fs.writeFileSync(outputPath, svg, 'utf8');
console.log(outputPath);
