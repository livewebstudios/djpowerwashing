// Derived image copies (public/images/derived/<name>-<width>.jpg) for srcset. The original file
// stays the src at its own URL; the copies only offer smaller sizes. Nothing is upscaled.
import fs from 'node:fs';
import path from 'node:path';

const DERIVED = path.resolve('public/images/derived');
const have = new Set(fs.existsSync(DERIVED) ? fs.readdirSync(DERIVED) : []);

// srcSet for an image src as written on the page (any relative prefix), or undefined if there are no copies.
export function derivedSet(src: string, width: number): string | undefined {
  const m = src.match(/^(.*?)images\/(?:blog\/)?([a-z0-9-]+)\.jpg$/);
  if (!m) return undefined;
  const [, pre, name] = m;
  const ws = [640, 960].filter((w) => w < width && have.has(`${name}-${w}.jpg`));
  if (!ws.length) return undefined;
  return [...ws.map((w) => `${pre}images/derived/${name}-${w}.jpg ${w}w`), `${src} ${width}w`].join(', ');
}

// Add srcset and sizes to every <img> in an HTML string that has derived copies.
export function addSrcsets(html: string, sizes: string): string {
  return html.replace(/<img\b[^>]*>/g, (tag) => {
    if (/\ssrcset=/.test(tag)) return tag;
    const src = (tag.match(/\ssrc="([^"]+)"/) || [])[1];
    const w = +((tag.match(/\swidth="(\d+)"/) || [])[1] || 0);
    const set = src && w ? derivedSet(src, w) : undefined;
    return set ? tag.replace(/<img\b/, `<img srcset="${set}" sizes="${sizes}"`) : tag;
  });
}
