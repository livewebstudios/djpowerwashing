// D&J Power Washing: the media pipeline (media and motion pass, handoff section 5).
// Copies the generated illustrations and backdrops from _handoff/media/raw/ into
// public/images/media/, the copies that ship and are committed.
//
//   node scripts/media.mjs                 # from the repo root
//   node scripts/media.mjs --src <folder>  # another raw folder
//
// Illustrations (ill-*): the source size (metadata stripped) plus a 640w copy.
// Backdrops (bd-*): a 1600w and a 960w copy only, JPEG quality 82 (76 if the 1600w file would
// pass 240 KB).
// Every output has its metadata stripped. A source under 100 KB is not re-encoded: its bytes are
// kept and only the metadata segments (APP1 to APP15, COM) are dropped, losslessly.
import fs from 'node:fs';
import path from 'node:path';
import sharp from 'sharp';

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const i = process.argv.indexOf('--src');
const SRC = path.resolve(ROOT, i > 0 ? process.argv[i + 1] : '_handoff/media/raw');
const OUT = path.join(ROOT, 'public/images/media');
fs.mkdirSync(OUT, { recursive: true });

// Drop APPn (n >= 1) and COM segments from a baseline or progressive JPEG without decoding it.
function stripJpeg(buf) {
  if (buf[0] !== 0xff || buf[1] !== 0xd8) throw new Error('not a JPEG');
  const parts = [buf.subarray(0, 2)];
  let p = 2;
  while (p < buf.length) {
    if (buf[p] !== 0xff) throw new Error(`bad marker at ${p}`);
    const m = buf[p + 1];
    if (m === 0xda) { parts.push(buf.subarray(p)); break; }        // start of scan: the rest is image data
    const len = buf.readUInt16BE(p + 2);
    const keep = !((m >= 0xe1 && m <= 0xef) || m === 0xfe);
    if (keep) parts.push(buf.subarray(p, p + 2 + len));
    p += 2 + len;
  }
  return Buffer.concat(parts);
}

const kb = (n) => `${(n / 1024).toFixed(1)} KB`;
const log = [];
for (const f of fs.readdirSync(SRC).filter((x) => /^(ill|bd)-[a-z0-9-]+\.jpg$/.test(x)).sort()) {
  const src = path.join(SRC, f);
  const buf = fs.readFileSync(src);
  const name = f.replace(/\.jpg$/, '');
  const { width } = await sharp(buf).metadata();
  if (name.startsWith('ill-')) {
    const full = buf.length < 100 * 1024 ? stripJpeg(buf) : await sharp(buf).jpeg({ quality: 82, mozjpeg: true }).toBuffer();
    // Re-encoding must not make a file bigger: keep the stripped original if it would.
    const best = full.length <= buf.length ? full : stripJpeg(buf);
    fs.writeFileSync(path.join(OUT, f), best);
    const small = await sharp(buf).resize({ width: 640 }).jpeg({ quality: 82, mozjpeg: true }).toBuffer();
    fs.writeFileSync(path.join(OUT, `${name}-640.jpg`), small);
    log.push(`${f}: ${width}w ${kb(best.length)}, 640w ${kb(small.length)}`);
  } else {
    for (const w of [1600, 960]) {
      let q = 82;
      let out = await sharp(buf).resize({ width: w }).jpeg({ quality: q, mozjpeg: true }).toBuffer();
      if (w === 1600 && out.length > 240 * 1024) { q = 76; out = await sharp(buf).resize({ width: w }).jpeg({ quality: q, mozjpeg: true }).toBuffer(); }
      fs.writeFileSync(path.join(OUT, `${name}-${w}.jpg`), out);
      log.push(`${name}-${w}.jpg: q${q} ${kb(out.length)}`);
    }
  }
}
console.log(log.join('\n'));
