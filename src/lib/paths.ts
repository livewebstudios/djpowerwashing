// Relative-path helper. Every internal link and asset path on the site is relative to the
// page's own folder (LWS path rule: sites move hosts before launch). Canonical and Open Graph
// URLs are the only absolute internal URLs.
//
//   rel('service-areas/lodi-nj.html', 'services.html')            -> '../services.html'
//   rel('service-areas/lodi-nj.html', 'service-areas/paramus-nj.html') -> 'paramus-nj.html'
//   rel('index.html', 'service-areas.html#north-jersey')          -> 'service-areas.html#north-jersey'
//   prefix('blog/my-post.html')                                    -> '../'
import path from 'node:path';

export function prefix(page: string): string {
  return '../'.repeat(page.split('/').length - 1);
}

export function rel(page: string, to: string): string {
  const [p, hash] = to.split('#');
  const out = path.posix.relative(path.posix.dirname(page), p) || path.posix.basename(p);
  return hash !== undefined ? `${out}#${hash}` : out;
}
