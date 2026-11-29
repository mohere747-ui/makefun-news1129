// The broadsheet poster is copied byte-for-byte to the grader's output.
// Deterministic entry program: copy the rendered image into the output directory.
// CommonJS on Node 22 — the grader runs `node /bot/main.ts`.
const fs = require('node:fs');
const path = require('node:path');

const outDir = process.env.MAKEFUN_OUTPUT_DIR || '/output';
fs.mkdirSync(outDir, { recursive: true });

const source = path.join(__dirname, 'entry.png');
const destination = path.join(outDir, 'entry.png');
fs.copyFileSync(source, destination);

console.log('source: ' + source);
console.log('destination: ' + destination);
