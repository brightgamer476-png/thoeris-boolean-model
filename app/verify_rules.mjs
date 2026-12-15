// Dump the generated JS model's complete next-state tables, for comparison
// against the Python model. Run via src/09_verify_js_rules.py, which supplies
// the output path and does the comparison.
//
//   node app/verify_rules.mjs <out.bin>
//
// Layout: Int32 little-endian, arch-major then env-major then state:
//   index = ((archIdx * 64) + envCode) * 8192 + state

import { writeFileSync } from "node:fs";
import {
  ARCHITECTURES, N_STATES, nextState, envFromCode,
} from "./rules.generated.js";

const outPath = process.argv[2];
if (!outPath) {
  console.error("usage: node app/verify_rules.mjs <out.bin>");
  process.exit(2);
}

const N_ENV = 64;
const total = ARCHITECTURES.length * N_ENV * N_STATES;
const buf = new Int32Array(total);

let w = 0;
for (const arch of ARCHITECTURES) {
  for (let code = 0; code < N_ENV; code++) {
    const env = envFromCode(code);
    for (let s = 0; s < N_STATES; s++) {
      buf[w++] = nextState(s, env, arch, null);
    }
  }
}

if (w !== total) {
  console.error(`wrote ${w} entries, expected ${total}`);
  process.exit(2);
}

writeFileSync(outPath, Buffer.from(buf.buffer, buf.byteOffset, buf.byteLength));
console.log(`js: ${total} successors written`);
