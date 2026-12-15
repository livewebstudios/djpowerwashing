// Build-time guard for the LWS path rule (relative paths for every internal asset).
// After the build:
//  - any root-relative reference Astro wrote ("/_astro/...") is rewritten relative to the page;
//  - every page is scanned for href="/..." or src="/..." and the build fails if one is left
//    (404.html is exempt: it carries <base href="/">, see src/pages/404.astro);
//  - _content/posts.json is copied to dist so its URL keeps working (robots.txt disallows it).
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

function walk(dir, out = []) {
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    const p = path.join(dir, e.name);
    if (e.isDirectory()) walk(p, out); else out.push(p);
  }
  return out;
}

export default function relativeAssets() {
  return {
    name: 'djpw-relative-assets',
    hooks: {
      'astro:build:done': ({ dir, logger }) => {
        const out = fileURLToPath(dir);
        const bad = [];
        for (const file of walk(out)) {
          const rel = path.relative(out, file).split(path.sep).join('/');
          if (rel.endsWith('.html') && !rel.startsWith('admin/')) {
            const prefix = '../'.repeat(rel.split('/').length - 1) || './';
            let html = fs.readFileSync(file, 'utf8');
            const fixed = html.replace(/(["'(])\/_astro\//g, `$1${prefix}_astro/`);
            if (fixed !== html) fs.writeFileSync(file, html = fixed);
            if (rel !== '404.html') {
              for (const m of html.matchAll(/\s(?:href|src|action|srcset|poster)="(\/(?!\/)[^"]*)"/g)) bad.push(`${rel}: ${m[1]}`);
            }
          } else if (rel.startsWith('_astro/') && rel.endsWith('.css')) {
            const css = fs.readFileSync(file, 'utf8');
            const fixed = css.replace(/url\(\/_astro\//g, 'url(./');
            if (fixed !== css) fs.writeFileSync(file, fixed);
          }
        }
        const root = fileURLToPath(new URL('../../', import.meta.url));
        fs.mkdirSync(path.join(out, '_content'), { recursive: true });
        fs.copyFileSync(path.join(root, '_content/posts.json'), path.join(out, '_content/posts.json'));
        if (bad.length) {
          throw new Error(`root-relative internal paths found (use relative paths):\n  ${bad.slice(0, 20).join('\n  ')}`);
        }
        logger.info('relative paths: ok');
      },
    },
  };
}
