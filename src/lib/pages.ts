// The ported pages: one JSON record and one <main> fragment per page in src/port/ (written by
// scripts/extract.mjs from the static site). Routes look pages up here by their output path.
export interface PageRecord {
  path: string;
  type: string;
  title: string;
  description: string | null;
  robots: string | null;
  canonical: string | null;
  meta: Array<{ property?: string; name?: string; content: string }>;
  jsonld: unknown[];
  preload: string[];
  preloadSets?: Array<{ href: string; srcset: string; sizes: string }>;   // responsive preloads, page-relative (Session 3)
  headExtra: Array<{ meta?: string; script?: string; content?: string }>;
  bodyClass: string | null;
  phone: 'north' | 'south';
  scripts: Array<{ src?: string; inline?: string }>;
}

const records = import.meta.glob<PageRecord>('../port/**/*.json', { eager: true, import: 'default' });
const fragments = import.meta.glob<string>('../port/**/*.html', { eager: true, query: '?raw', import: 'default' });

const key = (page: string) => '../port/' + page.replace(/\.html$/, '');

export function getPage(page: string): { rec: PageRecord; html: string } {
  const rec = records[key(page) + '.json'];
  const html = fragments[key(page) + '.html'];
  if (!rec || html === undefined) throw new Error(`no ported page for ${page}`);
  return { rec, html };
}

export function allPages(): PageRecord[] {
  return Object.values(records);
}

// Output paths for one folder, e.g. pathsIn('services') -> [{ params: { slug: 'awning-cleaning' } }, ...]
export function pathsIn(folder: string, types?: string[]) {
  return allPages()
    .filter((r) => (folder ? r.path.startsWith(folder + '/') : !r.path.includes('/')))
    .filter((r) => !types || types.includes(r.type))
    .map((r) => r.path.replace(/^.*\//, '').replace(/\.html$/, ''));
}

// Split a fragment at its <!--ASTRO:Name--> placeholders: [html, 'Name', html, 'Name', html, ...]
export function splitFragment(html: string): string[] {
  return html.split(/<!--ASTRO:([A-Za-z0-9]+)-->/);
}
