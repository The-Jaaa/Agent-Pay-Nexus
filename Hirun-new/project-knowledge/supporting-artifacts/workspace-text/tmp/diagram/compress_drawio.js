const fs = require('fs');
const zlib = require('zlib');

const input = 'C:/Users/USER/Documents/ChatGPT/proj/output/diagrams/AgentPay_Nexus_Proposal_Based_Native_Activity_Diagram.drawio';
const output = 'C:/Users/USER/Documents/ChatGPT/proj/output/diagrams/AgentPay_Nexus_Proposal_Based_Native_Activity_Diagram_Compressed.drawio';

const source = fs.readFileSync(input, 'utf8');
const match = source.match(/<mxGraphModel[\s\S]*<\/mxGraphModel>/);
if (!match) throw new Error('mxGraphModel not found');

// Draw.io's native compressed payload is URI-encoded XML, raw-DEFLATE compressed,
// then Base64 encoded. Lucidchart's Draw.io importer expects this representation.
const payload = zlib
  .deflateRawSync(Buffer.from(encodeURIComponent(match[0]), 'utf8'))
  .toString('base64');

const result = `<?xml version="1.0" encoding="UTF-8"?>\n` +
  `<mxfile host="app.diagrams.net" modified="2026-09-24T00:00:00.000Z" agent="Codex" version="24.7.17" type="device">\n` +
  `  <diagram id="agentpay-native-activity" name="Final Native Activity Diagram">${payload}</diagram>\n` +
  `</mxfile>\n`;

fs.writeFileSync(output, result, 'utf8');
console.log(output);
