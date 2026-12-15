// S2 T3 (dev time, run once): New Jersey county shapes for the service areas hub map.
//
// Source: us-atlas 3 counties-10m.json (Census Bureau cartographic boundary files, 2017),
// state FIPS 34. Projected with d3-geo (transverse Mercator on NJ's state-plane meridian,
// 74.5 W) and written as plain SVG path data to scripts/data/nj-counties.json.
// The static site turned that into the inline SVG on service-areas.html (now in the ported
// fragment src/port/service-areas.html; Session 3 builds the map island from it). Nothing here
// runs on the live site.
//
//   npm install   (d3-geo, topojson-client and us-atlas are devDependencies)
//   node scripts/s2_t3_map.mjs

import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { geoTransverseMercator, geoPath } from 'd3-geo';
import { feature } from 'topojson-client';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const topo = JSON.parse(fs.readFileSync(path.join(ROOT, 'node_modules/us-atlas/counties-10m.json'), 'utf8'));
const all = feature(topo, topo.objects.counties);
const nj = { type: 'FeatureCollection', features: all.features.filter((f) => String(f.id).startsWith('34')) };
if (nj.features.length !== 21) throw new Error(`expected 21 NJ counties, got ${nj.features.length}`);

const W = 520;
const H = 860;
const PAD = 12;
const projection = geoTransverseMercator().rotate([74.5, 0]).fitExtent([[PAD, PAD], [W - PAD, H - PAD]], nj);
const pathGen = geoPath(projection).digits(1);

// Trim the empty space the fit leaves above/below (NJ is taller than it is wide at this ratio).
const [[x0, y0], [x1, y1]] = pathGen.bounds(nj);
const viewBox = [Math.floor(x0) - PAD, Math.floor(y0) - PAD, Math.ceil(x1 - x0) + 2 * PAD, Math.ceil(y1 - y0) + 2 * PAD];

const counties = {};
for (const f of nj.features) {
  const name = f.properties.name;
  const [cx, cy] = pathGen.centroid(f);
  counties[name] = { fips: String(f.id), d: pathGen(f), cx: +cx.toFixed(1), cy: +cy.toFixed(1) };
}
// Home base marker: Saddle Brook, NJ (approx. 40.899 N, 74.093 W).
const [sbx, sby] = projection([-74.0929, 40.8987]);

const out = {
  source: 'us-atlas 3.0.1 counties-10m.json (US Census Bureau cartographic boundary files, 2017), FIPS 34',
  projection: 'd3.geoTransverseMercator().rotate([74.5, 0])',
  viewBox,
  saddleBrook: [+sbx.toFixed(1), +sby.toFixed(1)],
  counties,
};
fs.mkdirSync(path.join(ROOT, 'scripts/data'), { recursive: true });
fs.writeFileSync(path.join(ROOT, 'scripts/data/nj-counties.json'), JSON.stringify(out, null, 1) + '\n');
console.log('viewBox', viewBox.join(' '), '| counties:', Object.keys(counties).sort().join(', '));
console.log('bytes of path data:', Object.values(counties).reduce((n, c) => n + c.d.length, 0));
