// Synthetic city, coordinates in metres. Each row-major 3x4 transform uses 48 bytes.
console.log(process.version, process.versions.zlib, require('node:os').endianness());
console.log('jitter raw_bytes gzip_bytes');
const { gzipSync } = require('node:zlib');
for (const jitter of [false, true]) {
  const m = new Float32Array(10000 * 10 * 8 * 12);
  let seed = 42;
  function offset() {
    seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
    return jitter ? (seed / 2 ** 32 - 0.5) * 0.1 : 0;
  }
  for (let i = 0; i < 800000; i++) {
    const b = Math.floor(i / 80);
    const x = (b % 100) * 30 + (i % 8) * 3 + offset();
    const y = Math.floor(b / 100) * 30;
    const z = Math.floor((i % 80) / 8) * 3 + offset();
    m.set([1,0,0,x, 0,1,0,y, 0,0,1,z], 12 * i);
  }
  console.log(jitter, m.byteLength, gzipSync(m, {level: 6}).length);
}
