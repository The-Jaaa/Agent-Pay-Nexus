const fs = require('fs');
const zlib = require('zlib');

const file = process.argv[2];
const source = fs.readFileSync(file, 'utf8');
const match = source.match(/<diagram[^>]*>([A-Za-z0-9+/=]+)<\/diagram>/);
if (!match) throw new Error('Compressed diagram payload not found');
const xml = decodeURIComponent(
  zlib.inflateRawSync(Buffer.from(match[1], 'base64')).toString('utf8'),
);

const labels = [...xml.matchAll(/value="([^"]*)"/g)]
  .map((m) => m[1])
  .filter(Boolean)
  .map((value) => value
    .replace(/&lt;/g, '<')
    .replace(/&gt;/g, '>')
    .replace(/&amp;/g, '&')
    .replace(/&quot;/g, '"')
    .replace(/<[^>]+>/g, ' ')
    .replace(/\\n/g, ' ')
    .replace(/\s+/g, ' ')
    .trim())
  .filter(Boolean);

console.log([...new Set(labels)].join('\n'));
