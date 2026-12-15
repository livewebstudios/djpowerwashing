// D&J Power Washing: Astro with React islands. Static output, one HTML file per page at the same
// URL as the static site (about.html, services/soft-house-wash.html, index.html, blog/index.html).
import { defineConfig } from 'astro/config';
import react from '@astrojs/react';
import relativeAssets from './src/integrations/relative-assets.mjs';

export default defineConfig({
  site: 'https://djpowerwashing.net',
  output: 'static',
  // 'preserve' writes src/pages/about.astro as about.html and src/pages/blog/index.astro as
  // blog/index.html ('file' would turn blog/index into blog.html).
  build: { format: 'preserve' },
  trailingSlash: 'ignore',
  compressHTML: false,
  integrations: [react(), relativeAssets()],
});
