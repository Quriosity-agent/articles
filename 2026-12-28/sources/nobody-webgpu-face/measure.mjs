// From a trusted, built Nobody checkout: node /path/to/measure.mjs
// Uses the same import graph as "npm run count". No changes to the checkout.
import { execFileSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { gzipSync } from 'node:zlib';
import assert from 'node:assert/strict';

const list = execFileSync(process.execPath, ['tools/count-lines.mjs', '--list'], { encoding: 'utf8' });
const files = new Set([...list.matchAll(/^\s*\d+ (src\/\S+)$/gm)].map(m => m[1]));
const summary = list.trimEnd().split('\n').at(-1);
assert.equal(files.size, Number(summary.match(/in (\d+) files/)[1]));
console.log(summary);
let sourceBytes = 0;
for (const f of files) sourceBytes += readFileSync(f).length;
let dataBytes = 0;
for (const age of ['08', '24', '', '90']) {
  const path = 'src/doku/ogrenci' + age + '.ts';
  assert(files.has(path));
  const line = readFileSync(path, 'utf8').split(/\r?\n/)[1];
  assert(line.startsWith('export const OGRENCI'));
  const size = Buffer.byteLength(line);
  console.log(path + ':2', size);
  dataBytes += size;
}
const html = readFileSync('dist/index.html');
console.log({ sourceBytes, dataBytes, percent: (100 * dataBytes / sourceBytes).toFixed(2),
  htmlBytes: html.length, gzipBytes: gzipSync(html).length });
