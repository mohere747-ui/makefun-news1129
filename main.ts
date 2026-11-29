// make.fun bounty "Sum up 29 November's world news in one image".
// The whole job is to ship the image we prepared next to this file.

// CommonJS on purpose: the sandbox runs `node main.ts` directly with no
// bundler or ESM setup, so use require() / __dirname, never `import`.
const fs = require('node:fs');
const path = require('node:path');

// /bot is read-only, so the only place we may write is the output directory.
const outputDir = process.env.MAKEFUN_OUTPUT_DIR || '/output';

// Recursive mkdir makes repeated runs safe (and works if the dir is missing).
fs.mkdirSync(outputDir, { recursive: true });

// entry.png lives beside main.ts at the repository root.
const source = path.join(__dirname, 'entry.png');
const destination = path.join(outputDir, 'entry.png');
// Deterministic copy: both grading runs write byte-identical output.
fs.copyFileSync(source, destination);
