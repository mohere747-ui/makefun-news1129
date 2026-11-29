// 29 November 2026 world news in one image.
// Ship the prepared news image to the output directory.
// CommonJS: the sandbox runs `node main.ts` with no bundler.
const fs = require('node:fs');
const path = require('node:path');

// Output location is configurable; /output is the default.
const outputDir = process.env.MAKEFUN_OUTPUT_DIR || '/output';

// Recursive mkdir is safe on repeated runs and missing parents.
fs.mkdirSync(outputDir, { recursive: true });

// entry.png sits beside this file.
const source = path.join(__dirname, 'entry.png');
const destination = path.join(outputDir, 'entry.png');

// copyFileSync writes identical bytes on every run.
fs.copyFileSync(source, destination);
