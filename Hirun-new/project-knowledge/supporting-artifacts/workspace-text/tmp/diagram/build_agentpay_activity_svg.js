const fs = require('fs');
const path = require('path');

const W = 1800;
const H = 3490;
const laneX = [60, 340, 620, 900, 1180, 1460];
const laneNames = [
  'User',
  'Shopping Agent',
  'Merchant & Cart',
  'Secure Wallet & AP2 Mandates',
  'Mock Bank & Payment',
  'Audit & Monitoring',
];

const out = [];
const nodes = new Map();

function esc(s) {
  return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
}

function add(s) { out.push(s); }

function wrap(text, max = 27) {
  const words = text.split(/\s+/);
  const lines = [];
  let line = '';
  for (const word of words) {
    if (!line) line = word;
    else if ((line + ' ' + word).length <= max) line += ' ' + word;
    else { lines.push(line); line = word; }
  }
  if (line) lines.push(line);
  return lines;
}

function multiline(cx, cy, text, opts = {}) {
  const lines = Array.isArray(text) ? text : wrap(text, opts.max || 27);
  const lineH = opts.lineH || 17;
  const start = cy - ((lines.length - 1) * lineH) / 2 + 1;
  add(`<text class="${opts.cls || 'nodeText'}" x="${cx}" y="${start}" text-anchor="middle">`);
  lines.forEach((line, i) => add(`<tspan x="${cx}" dy="${i === 0 ? 0 : lineH}">${esc(line)}</tspan>`));
  add('</text>');
}

function laneCenter(lane) { return laneX[lane] + 140; }

function action(id, lane, y, text, opts = {}) {
  const w = opts.w || 220;
  const h = opts.h || 60;
  const cx = opts.cx || laneCenter(lane);
  const x = cx - w / 2;
  add(`<rect class="action" x="${x}" y="${y}" width="${w}" height="${h}" rx="16"/>`);
  multiline(cx, y + h / 2, text, {max: opts.max || 28, lineH: opts.lineH || 17, cls: opts.cls || 'nodeText'});
  nodes.set(id, {id, type: 'action', x, y, w, h, cx, cy: y + h / 2, lane});
}

function decision(id, lane, y, text, opts = {}) {
  const s = opts.s || 76;
  const cx = opts.cx || laneCenter(lane);
  const cy = y + s / 2;
  add(`<polygon class="decision" points="${cx},${y} ${cx + s/2},${cy} ${cx},${y+s} ${cx-s/2},${cy}"/>`);
  multiline(cx, cy, text, {max: opts.max || 16, lineH: 15, cls: 'decisionText'});
  nodes.set(id, {id, type: 'decision', x: cx-s/2, y, w:s, h:s, cx, cy, lane});
}

function initial(id, lane, y) {
  const cx = laneCenter(lane);
  add(`<circle class="initial" cx="${cx}" cy="${y}" r="13"/>`);
  nodes.set(id, {id, type:'initial', x:cx-13, y:y-13, w:26, h:26, cx, cy:y, lane});
}

function finalNode(id, lane, y, opts = {}) {
  const cx = opts.cx || laneCenter(lane);
  add(`<circle class="finalOuter" cx="${cx}" cy="${y}" r="16"/><circle class="finalInner" cx="${cx}" cy="${y}" r="9"/>`);
  nodes.set(id, {id, type:'final', x:cx-16, y:y-16, w:32, h:32, cx, cy:y, lane});
}

function note(x, y, w, h, text) {
  const fold = 22;
  add(`<path class="note" d="M${x},${y} H${x+w-fold} L${x+w},${y+fold} V${y+h} H${x} Z"/>`);
  add(`<path class="noteFold" d="M${x+w-fold},${y} V${y+fold} H${x+w}"/>`);
  multiline(x+w/2, y+h/2, text, {max:31, lineH:16, cls:'noteText'});
}

function pt(n, side) {
  if (side === 'top') return [n.cx, n.y];
  if (side === 'bottom') return [n.cx, n.y+n.h];
  if (side === 'left') return [n.x, n.cy];
  return [n.x+n.w, n.cy];
}

function connector(fromId, toId, opts = {}) {
  const a = nodes.get(fromId), b = nodes.get(toId);
  const fromSide = opts.from || 'bottom';
  const toSide = opts.to || 'top';
  const [sx, sy] = pt(a, fromSide);
  const [tx, ty] = pt(b, toSide);
  let points;
  if (opts.points) points = [[sx,sy], ...opts.points, [tx,ty]];
  else if (fromSide === 'bottom' && toSide === 'top') {
    const my = opts.midY || Math.round((sy + ty) / 2);
    points = [[sx,sy],[sx,my],[tx,my],[tx,ty]];
  } else {
    const mx = opts.midX || Math.round((sx + tx) / 2);
    points = [[sx,sy],[mx,sy],[mx,ty],[tx,ty]];
  }
  add(`<polyline class="flow" points="${points.map(p=>p.join(',')).join(' ')}" marker-end="url(#arrow)"/>`);
  if (opts.label) {
    const lx = opts.labelX ?? points[Math.floor(points.length/2)][0];
    const ly = opts.labelY ?? points[Math.floor(points.length/2)][1] - 7;
    add(`<text class="guard" x="${lx}" y="${ly}" text-anchor="middle">${esc(opts.label)}</text>`);
  }
}

add(`<?xml version="1.0" encoding="UTF-8"?>`);
add(`<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">`);
add(`<defs>
  <marker id="arrow" markerWidth="10" markerHeight="8" refX="9" refY="4" orient="auto"><path d="M0,0 L10,4 L0,8 Z" fill="#334155"/></marker>
  <style>
    .title{font:700 30px Arial,sans-serif;fill:#0f172a}.subtitle{font:500 18px Arial,sans-serif;fill:#475569}
    .lane{fill:#f8fafc;stroke:#94a3b8;stroke-width:2}.laneAlt{fill:#f1f5f9;stroke:#94a3b8;stroke-width:2}.laneHead{fill:#17324d}.laneText{font:700 17px Arial,sans-serif;fill:white}
    .action{fill:#eaf3ff;stroke:#2563eb;stroke-width:2.2}.decision{fill:#fff0f6;stroke:#db2777;stroke-width:2.2}
    .nodeText{font:600 14px Arial,sans-serif;fill:#0f172a}.smallNodeText{font:600 11px Arial,sans-serif;fill:#0f172a}.decisionText{font:700 12px Arial,sans-serif;fill:#831843}
    .initial{fill:#0f172a}.finalOuter{fill:white;stroke:#0f172a;stroke-width:3}.finalInner{fill:#0f172a}
    .flow{fill:none;stroke:#334155;stroke-width:2.2;stroke-linejoin:round;stroke-linecap:round}.guard{font:700 13px Arial,sans-serif;fill:#9d174d}
    .note{fill:#fff7d6;stroke:#b45309;stroke-width:2}.noteFold{fill:none;stroke:#b45309;stroke-width:2}.noteText{font:600 13px Arial,sans-serif;fill:#78350f}
  </style>
</defs>`);

add(`<rect width="${W}" height="${H}" fill="white"/>`);
add(`<text class="title" x="${W/2}" y="48" text-anchor="middle">AgentPay - Nexus - Proposed End-to-End Purchase Activity</text>`);
add(`<text class="subtitle" x="${W/2}" y="80" text-anchor="middle">Proposal-based design (pre-implementation)</text>`);

laneNames.forEach((name, i) => {
  add(`<rect class="${i%2 ? 'laneAlt' : 'lane'}" x="${laneX[i]}" y="120" width="280" height="3330"/>`);
  add(`<rect class="laneHead" x="${laneX[i]}" y="120" width="280" height="70"/>`);
  multiline(laneX[i]+140, 155, name, {max:25, lineH:18, cls:'laneText'});
});

note(1490, 220, 220, 132, ['Every component emits actor,', 'timestamp, trace ID,', 'transaction ID, action and', 'outcome for critical transitions.']);

initial('start',0,225);
action('signin',0,260,'Sign in with mock identity');
action('authn',1,350,'Validate identity and role');
decision('authd',1,440,'Access authorized?');
action('unauth',1,555,'Display unauthorized-access error',{w:200});
finalNode('unauthFinal',1,585,{cx:605});

action('request',0,555,'Submit natural-language shopping request');
action('intent',1,650,'Record intent and constraints');
action('search',2,745,'Search catalogue');
decision('available',2,835,'Product available?');
action('unavailable',1,945,'Show unavailable / changed-terms message');
decision('revise',0,1040,'Revise request?');
finalNode('cancelFinal',0,1165);

action('select',0,945,'Select item and quantity');
action('validatePI',2,1040,'Validate current price and inventory');
decision('piValid',2,1130,'Price and stock valid?');
action('checkout',2,1240,'Create and sign checkout evidence');
action('verifyCheckout',3,1335,'Verify checkout schema, signature, expiry, identity and binding',{h:76,max:25});
decision('checkoutValid',3,1440,'Checkout evidence valid and current?',{s:86,max:15});
action('checkoutReject',1,1555,'Show structured rejection or pending status');
action('checkoutAudit',5,1640,'Record checkout verification outcome');
finalNode('checkoutFinal',5,1730);

action('terms',3,1555,'Display exact checkout terms and constraints');
decision('approve',0,1660,'Approve purchase?');
action('userReject',3,1765,'Record user rejection');
action('rejectAudit',5,1850,'Record approval outcome');
finalNode('rejectFinal',5,1940);

action('paymentEvidence',3,1845,'Create and sign payment evidence');
action('verifyPayment',4,1940,'Verify payment evidence and checkout binding');
decision('paymentValid',4,2030,'Payment evidence valid?');
action('paymentReject',1,2140,'Show structured rejection or pending status');
action('paymentAudit',5,2225,'Record payment verification outcome');
finalNode('paymentFinal',5,2315);

action('bankChecks',4,2140,'Check account status, balance, limits and idempotency',{h:72,max:25});
decision('duplicate',4,2240,'Duplicate identifier?');
action('prior',4,2350,'Return prior decision; no new ledger entry');
decision('funds',4,2440,'Funds and limits sufficient?');
action('decline',4,2550,'Record declined decision');
action('approveBank',4,2640,'Record approved decision, ledger entry and receipt',{h:72,max:24});
decision('bankMerge',4,2740,'Merge');

action('validateResult',2,2830,'Validate payment result');
decision('status',2,2920,'Payment result status?');
action('completeOrder',2,3040,'Complete order and update inventory',{cx:665,w:82,h:84,max:12,lineH:13,cls:'smallNodeText'});
action('leaveIncomplete',2,3040,'Leave order incomplete',{cx:760,w:82,h:84,max:12,lineH:13,cls:'smallNodeText'});
action('keepPending',2,3040,'Keep order pending',{cx:855,w:82,h:84,max:12,lineH:13,cls:'smallNodeText'});
decision('resultMerge',2,3150,'Merge');
action('auditFinal',5,3240,'Correlate trace and transaction events; update timeline and health',{h:72,max:25});
action('displayFinal',1,3330,'Display confirmation, rejection, or pending status',{h:72,max:25});
finalNode('end',0,3430);

connector('start','signin');
connector('signin','authn');
connector('authn','authd');
connector('authd','unauth',{from:'right',to:'top',label:'[No]',labelX:500,labelY:515,points:[[520,478],[520,530],[480,530]]});
connector('unauth','unauthFinal',{from:'right',to:'left'});
connector('authd','request',{from:'left',to:'top',label:'[Yes]',labelX:270,labelY:520,points:[[300,478],[260,478],[260,535],[200,535]]});
connector('request','intent');
connector('intent','search');
connector('search','available');
connector('available','unavailable',{from:'left',to:'top',label:'[No]',labelX:555,labelY:920,points:[[682,873],[560,873],[560,925],[480,925]]});
connector('available','select',{from:'left',to:'top',label:'[Yes]',labelX:410,labelY:900,points:[[682,890],[410,890],[410,925],[200,925]]});
connector('unavailable','revise',{from:'left',to:'top'});
connector('revise','request',{from:'left',to:'left',label:'[Yes - revise]',labelX:105,labelY:820,points:[[80,1078],[35,1078],[35,585],[90,585]]});
connector('revise','cancelFinal',{label:'[No - cancel]',labelX:265,labelY:1140});
connector('select','validatePI');
connector('validatePI','piValid');
connector('piValid','unavailable',{from:'left',to:'bottom',label:'[No]',labelX:540,labelY:1085,points:[[682,1168],[570,1168],[570,1025],[480,1025]]});
connector('piValid','checkout',{label:'[Yes]',labelX:825,labelY:1218});
connector('checkout','verifyCheckout');
connector('verifyCheckout','checkoutValid');
connector('checkoutValid','checkoutReject',{from:'left',to:'top',label:'[No]',labelX:785,labelY:1535,points:[[902,1483],[785,1483],[785,1535],[480,1535]]});
connector('checkoutReject','checkoutAudit');
connector('checkoutAudit','checkoutFinal');
connector('checkoutValid','terms',{label:'[Yes]',labelX:1115,labelY:1535});
connector('terms','approve');
connector('approve','userReject',{from:'right',to:'top',label:'[Rejected]',labelX:665,labelY:1745,points:[[238,1698],[665,1698],[665,1745],[1040,1745]]});
connector('userReject','rejectAudit');
connector('rejectAudit','rejectFinal');
connector('approve','paymentEvidence',{from:'right',to:'top',label:'[Approved]',labelX:560,labelY:1720,points:[[238,1688],[560,1688],[560,1725],[1040,1725]]});
connector('paymentEvidence','verifyPayment');
connector('verifyPayment','paymentValid');
connector('paymentValid','paymentReject',{from:'left',to:'top',label:'[No: expired / altered / invalid signature]',labelX:875,labelY:2122,points:[[1182,2068],[875,2068],[875,2120],[480,2120]]});
connector('paymentReject','paymentAudit');
connector('paymentAudit','paymentFinal');
connector('paymentValid','bankChecks',{label:'[Yes]',labelX:1395,labelY:2120});
connector('bankChecks','duplicate');
connector('duplicate','prior',{from:'right',to:'top',label:'[Yes]',labelX:1425,labelY:2330,points:[[1358,2278],[1425,2278],[1425,2330],[1320,2330]]});
connector('duplicate','funds',{label:'[No]',labelX:1338,labelY:2420});
connector('prior','bankMerge',{from:'right',to:'right',label:'[Prior result]',labelX:1440,labelY:2550,points:[[1430,2380],[1450,2380],[1450,2778],[1358,2778]]});
connector('funds','decline',{from:'left',to:'top',label:'[No]',labelX:1260,labelY:2530,points:[[1182,2478],[1160,2478],[1160,2530],[1320,2530]]});
connector('funds','approveBank',{label:'[Yes]',labelX:1388,labelY:2618});
connector('decline','bankMerge',{from:'left',to:'left',label:'[Declined]',labelX:1190,labelY:2685,points:[[1210,2580],[1160,2580],[1160,2778],[1282,2778]]});
connector('approveBank','bankMerge',{label:'[Approved]',labelX:1398,labelY:2722});
connector('bankMerge','validateResult');
connector('validateResult','status');
connector('status','completeOrder',{from:'left',to:'top',label:'[Approved]',labelX:690,labelY:3020,points:[[722,2958],[665,2958],[665,3020]]});
connector('status','leaveIncomplete',{label:'[Declined]',labelX:760,labelY:3020});
connector('status','keepPending',{from:'right',to:'top',label:'[Pending / Error]',labelX:840,labelY:3020,points:[[798,2958],[855,2958],[855,3020]]});
connector('completeOrder','resultMerge',{from:'bottom',to:'left',points:[[665,3124],[665,3188],[722,3188]]});
connector('leaveIncomplete','resultMerge');
connector('keepPending','resultMerge',{from:'bottom',to:'right',points:[[855,3124],[855,3188],[798,3188]]});
connector('resultMerge','auditFinal',{from:'right',to:'top',label:'[Outcome]',labelX:1200,labelY:3220,points:[[798,3188],[1200,3188],[1200,3220],[1600,3220]]});
connector('auditFinal','displayFinal',{from:'left',to:'right',points:[[1460,3276],[1230,3276],[1230,3366],[560,3366]]});
connector('displayFinal','end',{from:'left',to:'right',points:[[340,3366],[250,3366],[250,3430],[216,3430]]});

add('</svg>');

const outDir = path.resolve(__dirname, '../../output/diagrams');
fs.mkdirSync(outDir, {recursive: true});
const outPath = path.join(outDir, 'AgentPay_Nexus_Proposed_UML_Activity_Diagram.svg');
fs.writeFileSync(outPath, out.join('\n'), 'utf8');
console.log(outPath);
