const fs = require('fs');
const path = require('path');
const PDFDocument = require('../pdfdeps/node_modules/pdfkit');

const OUT_DIR = path.resolve(__dirname, '../../output/pdf');
const OUT = path.join(OUT_DIR, 'AgentPay_Nexus_UML_Activity_Diagram_Full_Description.pdf');
fs.mkdirSync(OUT_DIR, { recursive: true });

const COLORS = {
  navy: '#102A43',
  blue: '#1F4E79',
  gold: '#D9A21B',
  ink: '#23384D',
  muted: '#5F7185',
  pale: '#F3F7FB',
  paleGold: '#FFF6DD',
  line: '#D6E0EA',
  white: '#FFFFFF',
  rose: '#A5225C',
};

const doc = new PDFDocument({
  size: 'A4',
  margins: { top: 60, bottom: 62, left: 56, right: 56 },
  bufferPages: true,
  info: {
    Title: 'AgentPay - Nexus UML Activity Diagram: Full Narrative Description',
    Author: 'AgentOps - Group 30',
    Subject: 'Proposal-based UML Activity Diagram narrative',
    Keywords: 'AgentPay Nexus, AP2, UML, Activity Diagram, AgentOps',
  },
});

doc.pipe(fs.createWriteStream(OUT));

const PAGE_W = doc.page.width;
const PAGE_H = doc.page.height;
const LEFT = 56;
const RIGHT = 56;
const CONTENT_W = PAGE_W - LEFT - RIGHT;
const CONTENT_BOTTOM = PAGE_H - 70;

function setFont(size = 10.5, bold = false, color = COLORS.ink) {
  doc.font(bold ? 'Helvetica-Bold' : 'Helvetica').fontSize(size).fillColor(color);
}

function addPageHeader() {
  doc.save();
  doc.rect(0, 0, PAGE_W, 14).fill(COLORS.navy);
  doc.rect(0, 14, PAGE_W, 3).fill(COLORS.gold);
  doc.restore();
}

function addContentPage(title, kicker = 'UML ACTIVITY DIAGRAM') {
  doc.addPage();
  addPageHeader();
  doc.y = 46;
  setFont(8.5, true, COLORS.gold);
  doc.text(kicker, LEFT, doc.y, { characterSpacing: 1.2 });
  doc.moveDown(0.45);
  setFont(21, true, COLORS.navy);
  doc.text(title, LEFT, doc.y, { width: CONTENT_W });
  doc.moveDown(0.35);
  doc.strokeColor(COLORS.line).lineWidth(1).moveTo(LEFT, doc.y).lineTo(PAGE_W - RIGHT, doc.y).stroke();
  doc.moveDown(0.8);
}

function ensureSpace(height = 80) {
  if (doc.y + height > CONTENT_BOTTOM) addContentPage('Narrative Description', 'AGENTPAY - NEXUS');
}

function paragraph(text, options = {}) {
  const size = options.size || 10.5;
  const color = options.color || COLORS.ink;
  const bold = !!options.bold;
  const gap = options.gap ?? 7;
  setFont(size, bold, color);
  doc.text(text, options.x || LEFT, options.y || doc.y, {
    width: options.width || CONTENT_W,
    align: options.align || 'justify',
    lineGap: options.lineGap ?? 2.5,
  });
  doc.y += gap;
}

function sectionHeading(number, title) {
  ensureSpace(78);
  const y = doc.y;
  doc.save();
  doc.circle(LEFT + 14, y + 13, 13).fill(COLORS.gold);
  setFont(10, true, COLORS.navy);
  doc.text(String(number), LEFT + 4, y + 7, { width: 20, align: 'center', lineBreak: false });
  setFont(13.5, true, COLORS.navy);
  doc.text(title, LEFT + 38, y + 4, { width: CONTENT_W - 38 });
  doc.restore();
  doc.y = Math.max(doc.y, y + 34);
}

function story(number, title, text) {
  sectionHeading(number, title);
  paragraph(text, { x: LEFT + 38, width: CONTENT_W - 38, gap: 10 });
}

function callout(title, text) {
  ensureSpace(100);
  const pad = 13;
  setFont(10.3, false, COLORS.ink);
  const h = doc.heightOfString(text, { width: CONTENT_W - pad * 2, lineGap: 2.2 }) + 50;
  const y = doc.y;
  doc.save();
  doc.roundedRect(LEFT, y, CONTENT_W, h, 7).fillAndStroke(COLORS.paleGold, '#E6C35B');
  setFont(10.5, true, COLORS.navy);
  doc.text(title, LEFT + pad, y + 12, { width: CONTENT_W - pad * 2 });
  setFont(10.1, false, COLORS.ink);
  doc.text(text, LEFT + pad, y + 30, { width: CONTENT_W - pad * 2, lineGap: 2.2 });
  doc.restore();
  doc.y = y + h + 12;
}

function laneRow(y, lane, responsibility, fill, h = 47) {
  const laneW = 136;
  doc.save();
  doc.rect(LEFT, y, CONTENT_W, h).fillAndStroke(fill, COLORS.line);
  setFont(9.4, true, COLORS.navy);
  doc.text(lane, LEFT + 10, y + 10, { width: laneW - 20, lineGap: 1 });
  setFont(9.4, false, COLORS.ink);
  doc.text(responsibility, LEFT + laneW, y + 8, { width: CONTENT_W - laneW - 12, lineGap: 1.5 });
  doc.restore();
}

function notationRow(y, symbol, meaning, h = 42) {
  doc.save();
  doc.rect(LEFT, y, CONTENT_W, h).fillAndStroke(COLORS.white, COLORS.line);
  setFont(9.5, true, COLORS.rose);
  doc.text(symbol, LEFT + 10, y + 9, { width: 145 });
  setFont(9.5, false, COLORS.ink);
  doc.text(meaning, LEFT + 160, y + 8, { width: CONTENT_W - 170, lineGap: 1.5 });
  doc.restore();
}

// Cover page.
addPageHeader();
doc.save();
doc.rect(0, 17, PAGE_W, 168).fill(COLORS.navy);
doc.rect(0, 185, PAGE_W, 7).fill(COLORS.gold);
doc.restore();

setFont(9, true, COLORS.gold);
doc.text('AGENTOPS | GROUP 30', LEFT, 52, { characterSpacing: 1.4 });
setFont(28, true, COLORS.white);
doc.text('AgentPay - Nexus', LEFT, 83, { width: CONTENT_W });
setFont(17, false, COLORS.white);
doc.text('UML Activity Diagram', LEFT, 124, { width: CONTENT_W });
setFont(12, false, '#D7E5F1');
doc.text('Full Narrative Description', LEFT, 153, { width: CONTENT_W });

doc.y = 238;
setFont(10, true, COLORS.gold);
doc.text('DOCUMENT PURPOSE', LEFT, doc.y, { characterSpacing: 1.1 });
doc.moveDown(0.8);
paragraph(
  'This document explains the complete proposal-based UML Activity Diagram as a continuous story. It describes the responsibility of every swimlane, the main purchase journey, all modeled decision paths, failure outcomes, audit behavior, and the UML notation used in the diagram.',
  { size: 12, lineGap: 4, align: 'left', gap: 24 }
);

callout(
  'Source of truth',
  'The software has not yet been implemented. Therefore, the activity flow is based strictly on the AgentOps draft proposal and represents the intended system behavior rather than verified source-code behavior.'
);

setFont(10.5, true, COLORS.navy);
doc.text('Project', LEFT, doc.y, { width: 100 });
setFont(10.5, false, COLORS.ink);
doc.text('AgentPay - Nexus', LEFT + 110, doc.y - 12, { width: 300 });
doc.moveDown(0.7);
setFont(10.5, true, COLORS.navy);
doc.text('Group', LEFT, doc.y, { width: 100 });
setFont(10.5, false, COLORS.ink);
doc.text('AgentOps - Group 30', LEFT + 110, doc.y - 12, { width: 300 });
doc.moveDown(0.7);
setFont(10.5, true, COLORS.navy);
doc.text('Diagram', LEFT, doc.y, { width: 100 });
setFont(10.5, false, COLORS.ink);
doc.text('Proposal-Based UML Activity Diagram', LEFT + 110, doc.y - 12, { width: 330 });

doc.y = 665;
setFont(9.5, true, COLORS.blue);
doc.text('Editable Lucidchart diagram', LEFT, doc.y);
setFont(9, false, COLORS.muted);
doc.text(
  'https://lucid.app/lucidchart/70b9e831-da52-4265-babf-cfec9bd05142/edit',
  LEFT,
  doc.y + 15,
  { width: CONTENT_W, link: 'https://lucid.app/lucidchart/70b9e831-da52-4265-babf-cfec9bd05142/edit', underline: true }
);

// Overview and swimlanes.
addContentPage('System Story at a Glance');
paragraph(
  'The diagram follows a human-present purchase journey. A user communicates a shopping request through a conversational agent. The merchant discovers and validates a product, the secure wallet presents the exact transaction for approval, and the mock bank authorizes or declines payment. Intent, Cart, and Payment Mandates form a verifiable evidence chain, while audit information makes important decisions and transaction states traceable.',
  { size: 11, lineGap: 3.2, gap: 16 }
);

setFont(13.5, true, COLORS.navy);
doc.text('Swimlane responsibilities', LEFT, doc.y);
doc.moveDown(0.7);
let y = doc.y;
const lanes = [
  ['User', 'Signs in, submits the shopping request, selects an item and quantity, revises or cancels requests, and approves or rejects the purchase.'],
  ['Shopping Agent', 'Validates access, captures intent and constraints, creates the Intent Mandate, communicates problems, and presents the final result.'],
  ['Merchant & Cart', 'Searches the catalogue, checks price and inventory, creates the signed Cart Mandate, validates the payment result, and completes the order.'],
  ['Secure Wallet & AP2', 'Verifies the Cart Mandate, displays the exact terms, records the user decision, and creates the signed Payment Mandate.'],
  ['Mock Bank & Payment', 'Verifies the Payment Mandate, checks the account, balance and limits, and records an approval or decline with ledger and receipt data when successful.'],
  ['Audit & Monitoring', 'Records verification and approval outcomes, correlates trace identifiers, and maintains the transaction timeline and observable evidence.'],
];
lanes.forEach((r, i) => { laneRow(y, r[0], r[1], i % 2 ? COLORS.white : COLORS.pale); y += 47; });
doc.y = y + 18;

callout(
  'Important modeling choice',
  'Audit and monitoring are cross-cutting responsibilities. Components emit traceable events during important decisions and mandate checks; the main business flow is not forced through the audit lane after every activity.'
);
callout(
  'Why there are no fork or join bars',
  'The proposal does not explicitly define parallel execution. Therefore, the diagram does not invent concurrency. Blank diamonds merge alternative outcomes; they do not synchronize parallel work.'
);

// Main story part 1.
addContentPage('End-to-End Purchase Story', 'PART 1 - REQUEST AND CART');
story(1, 'The journey begins',
  'The activity starts at the UML initial node. The user signs in with a simulated identity. The Shopping Agent validates the identity and the user role before allowing the purchase journey to continue.');
story(2, 'Authorization is checked',
  'The first decision asks whether the user is authorized. An unauthorized user receives an access error and the activity ends. An authorized user proceeds to submit a natural-language shopping request.');
story(3, 'The Shopping Agent understands the request',
  'The Shopping Agent captures the requested product and relevant constraints, such as quantity, price expectations, and spending restrictions. It then creates the Intent Mandate, which provides the first piece of evidence in the AP2 mandate chain.');
story(4, 'The Merchant searches the catalogue',
  'The Merchant & Cart component searches the product catalogue. The Product Available decision separates the successful discovery path from the unavailable-product path.');
addContentPage('End-to-End Purchase Story', 'PART 1 - REQUEST AND CART (CONTINUED)');
story(5, 'An unavailable product can be revised or cancelled',
  'If the product is unavailable, the Shopping Agent informs the user. The user may revise the request, in which case the flow returns to Submit Shopping Request through a merge node. If the user cancels, the activity reaches a final node.');
story(6, 'The selected item is validated',
  'When a product is available, the user selects the item and quantity. The Merchant validates the current price and inventory. This protects the transaction from proceeding with an outdated price or insufficient stock.');
story(7, 'Changed terms return control to the user',
  'If price or stock validation fails, the Shopping Agent displays the changed price or inventory information. The user can revise the request and repeat the shopping flow or cancel the transaction.');
story(8, 'A valid cart becomes signed evidence',
  'When price and inventory are valid, the Merchant creates and signs the Cart Mandate. This mandate records the merchant-approved transaction terms and becomes the second element in the evidence chain.');

// Main story part 2.
addContentPage('End-to-End Purchase Story', 'PART 2 - WALLET APPROVAL');
story(9, 'The wallet verifies the Cart Mandate',
  'The Secure Wallet verifies the Cart Mandate, including its digital signature, expiry information, and associated identity. The Cart Mandate Valid decision determines whether the transaction can be shown for approval.');
story(10, 'Invalid cart evidence is rejected safely',
  'If the Cart Mandate is invalid, expired, or altered, the Shopping Agent displays a cart-mandate rejection. Audit & Monitoring records the verification outcome, and the activity ends without creating a payment instruction.');
story(11, 'The exact transaction is shown to the user',
  'If the Cart Mandate is valid, the Secure Wallet displays the exact item, price, merchant, expiry, and spending constraints. This makes the approval human-present and ensures that the user sees the terms that will be signed.');
story(12, 'The user approves or rejects the purchase',
  'The Approve Purchase decision models the user choice. A rejection is recorded by the wallet, the approval outcome is written to the audit trail, and the activity ends without payment execution.');
story(13, 'Approval creates the Payment Mandate',
  'When the user approves, the Secure Wallet creates and signs the Payment Mandate. This mandate represents explicit authorization to execute the payment and completes the Intent, Cart, and Payment Mandate chain.');

callout(
  'Evidence-chain meaning',
  'The Intent Mandate records what the user wants, the Cart Mandate records the merchant-approved terms, and the Payment Mandate records the user-authorized payment. Their signatures and identities make the journey verifiable and auditable.'
);

// Main story part 3.
addContentPage('End-to-End Purchase Story', 'PART 3 - PAYMENT AND COMPLETION');
story(14, 'The Mock Bank verifies payment authorization',
  'The Mock Bank verifies the Payment Mandate, including its signature and expiry. If the mandate is invalid, expired, or altered, the Shopping Agent displays a payment-mandate rejection, Audit & Monitoring records the outcome, and the activity ends.');
story(15, 'The account and limits are checked',
  'For a valid Payment Mandate, the Mock Bank checks the simulated account, available balance, and transaction limits. The Funds & Limits Sufficient decision determines whether payment is approved or declined.');
story(16, 'The Mock Bank records a decision',
  'Insufficient funds or exceeded limits produce a declined decision. Sufficient funds and acceptable limits produce an approval, a mock ledger entry, and a receipt. A blank merge diamond combines these mutually exclusive bank outcomes before the result returns to the merchant.');
story(17, 'The Merchant handles the payment result',
  'The Merchant validates the returned payment result. If the payment is approved, the order is completed and inventory is updated. If it is declined, the order remains incomplete. A second merge node combines these alternative outcomes.');
story(18, 'Audit information is correlated',
  'Audit & Monitoring correlates trace identifiers, mandate-verification results, and the transaction timeline. This provides an observable record of the important decisions, signatures, and transaction states described by the proposal.');
story(19, 'The final outcome is presented',
  'The Shopping Agent displays either a purchase confirmation or a rejection status to the user. The control flow then reaches the UML activity final node, completing the end-to-end journey.');

// Alternative paths and notation.
addContentPage('Alternative Paths and UML Meaning');
setFont(13.5, true, COLORS.navy);
doc.text('Important alternative and termination paths', LEFT, doc.y);
doc.moveDown(0.7);
const alternatives = [
  ['Unauthorized access', 'Display the access error and terminate before shopping begins.'],
  ['Product unavailable', 'Let the user revise the request and loop back, or cancel and terminate.'],
  ['Price or inventory invalid', 'Show the changed terms, then revise and loop back or cancel.'],
  ['Cart Mandate invalid', 'Reject the cart evidence, record the verification outcome, and terminate.'],
  ['User rejects approval', 'Record the rejection, write the audit outcome, and terminate without payment.'],
  ['Payment Mandate invalid', 'Reject the payment evidence, record the outcome, and terminate.'],
  ['Insufficient funds or limits', 'Record a decline, keep the order incomplete, audit the result, and show rejection.'],
];
y = doc.y;
alternatives.forEach((r, i) => { laneRow(y, r[0], r[1], i % 2 ? COLORS.white : COLORS.pale, 43); y += 43; });
doc.y = y + 20;

setFont(13.5, true, COLORS.navy);
doc.text('How the UML notation is used', LEFT, doc.y);
doc.moveDown(0.7);
y = doc.y;
const notation = [
  ['Filled black circle', 'Initial node: the real beginning of the activity.'],
  ['Rounded rectangle', 'Action: a user or system activity written as an action-oriented phrase.'],
  ['Diamond with a question', 'Decision node: one incoming flow and guarded alternative outcomes.'],
  ['Blank diamond', 'Merge node: combines mutually exclusive alternatives into one continuing flow.'],
  ['Solid arrow', 'Control flow: indicates the direction and sequence of activities.'],
  ['Bullseye symbol', 'Activity final node: terminates that activity path.'],
];
notation.forEach((r) => { notationRow(y, r[0], r[1], 38); y += 38; });
doc.y = y + 14;

// Final interpretation page.
addContentPage('Overall Interpretation', 'CONCLUSION');
paragraph(
  'The UML Activity Diagram presents AgentPay - Nexus as a controlled, evidence-driven payment journey. The user remains responsible for the final purchase approval, while the Shopping Agent coordinates the experience, the Merchant confirms commercial terms, the Secure Wallet protects the approval and mandate chain, and the Mock Bank executes a simulated authorization decision.',
  { size: 11.2, lineGap: 3.5, gap: 14 }
);
paragraph(
  'The central design idea is not merely to move money. It is to prove why the transaction occurred. The Intent Mandate explains what was requested, the Cart Mandate records what the merchant offered, and the Payment Mandate records what the user authorized. Verification, digital signatures, expiry checks, trace identifiers, the transaction timeline, and the audit trail make the proposed demonstration accountable and observable.',
  { size: 11.2, lineGap: 3.5, gap: 14 }
);
paragraph(
  'The failure paths are equally important. Unauthorized users, unavailable products, price or stock mismatches, invalid or expired mandates, user rejection, insufficient funds, and exceeded transaction limits all stop or redirect the journey safely. These alternatives demonstrate that AgentPay - Nexus is intended to reject unsafe or inconsistent transactions instead of silently continuing.',
  { size: 11.2, lineGap: 3.5, gap: 18 }
);

callout(
  'Scope statement',
  'This is a proposal-level activity model for a mock demonstration. It does not claim real banking integration, live funds, a production card network, PCI certification, or production-grade legal and compliance approval.'
);

setFont(13.5, true, COLORS.navy);
doc.text('One-sentence summary', LEFT, doc.y);
doc.moveDown(0.65);
paragraph(
  'AgentPay - Nexus transforms a conversational shopping request into a merchant-approved cart and a user-authorized mock payment, while preserving a signed and traceable AP2 evidence chain from intent to final transaction outcome.',
  { size: 12, bold: true, color: COLORS.blue, lineGap: 4, align: 'left' }
);

// Page numbers and footer are applied after all content is buffered.
const range = doc.bufferedPageRange();
for (let i = range.start; i < range.start + range.count; i++) {
  doc.switchToPage(i);
  const savedBottomMargin = doc.page.margins.bottom;
  doc.page.margins.bottom = 0;
  doc.save();
  doc.strokeColor(COLORS.line).lineWidth(0.8).moveTo(LEFT, PAGE_H - 49).lineTo(PAGE_W - RIGHT, PAGE_H - 49).stroke();
  setFont(8.5, false, COLORS.muted);
  doc.text('AgentOps - Group 30 | AgentPay - Nexus', LEFT, PAGE_H - 39, { width: 300, lineBreak: false });
  doc.text(`Page ${i + 1} of ${range.count}`, PAGE_W - RIGHT - 90, PAGE_H - 39, { width: 90, align: 'right', lineBreak: false });
  doc.restore();
  doc.page.margins.bottom = savedBottomMargin;
}

doc.end();
console.log(OUT);
