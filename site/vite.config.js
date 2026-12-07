import { defineConfig } from 'vite';
import { readFileSync } from 'node:fs';
import { periods, galleryTime, galleryBackground, initGalleryClock } from './src/lighting/gallery-periods.js';
import { realmColors } from './src/theme/palette-runtime.mjs';
import { realmScreen } from './src/realms/v18-routes.mjs';
import { attachPoster, pickPoster } from './src/realms/host/poster.mjs';

const read = path => readFileSync(new URL(path, import.meta.url), 'utf8');
const palettes = Object.fromEntries(periods.map(([, period]) =>
  [period, realmColors('study', { first: period, second: period, mix: 0 })]));
const { faces } = JSON.parse(read('./public/fonts/index.v1.json'));
const bootFonts = ['F6-400', 'F4-400i'].map(face => faces[face].firstScreen.path);

function applyRealmBoot() {
  const root = document.documentElement;
  if (new URLSearchParams(location.search).get('v18') !== '1' || !realmScreen(location.hash, location.search)) return;
  root.dataset.v18Realm = '';
  for (const [role, color] of Object.entries(palettes[root.dataset.period])) root.style.setProperty('--realm-' + role, color);
  for (const path of bootFonts) {
    const link = document.createElement('link');
    link.rel = 'preload'; link.as = 'font'; link.type = 'font/woff2'; link.crossOrigin = 'anonymous';
    link.href = './fonts/' + path;
    document.head.append(link);
  }
}

export default defineConfig({
  base: './',
  plugins: [{
    name: 'gallery-first-paint',
    transformIndexHtml: {
      order:'pre',
      handler(html) {
        const code = [`const periods=${JSON.stringify(periods)};`, galleryTime, galleryBackground, initGalleryClock,
          `const palettes=${JSON.stringify(palettes)};const bootFonts=${JSON.stringify(bootFonts)};`,
          realmScreen, applyRealmBoot, 'initGalleryClock();applyRealmBoot();'].join('\n');
        const posterManifest = JSON.parse(read('./public/v18/poster/posters.v1.json'));
        const poster = [pickPoster, attachPoster,
          `if(document.documentElement.hasAttribute('data-v18-realm')) window.v18Poster=attachPoster(document.querySelector('[data-v18-poster]'),${JSON.stringify(posterManifest)});`].join('\n');
        return html.replace('<!-- gallery-clock -->', `<script>{${code}}</script>`)
          .replace('<!-- realm-critical-css -->', () => `<style>${read('./src/realms/first-screen.css')}</style>`)
          .replace('<!-- realm-poster -->', () => `<script>{${poster}}</script>`);
      }
    }
  }, {
    name: 'first-screen-static-imports',
    generateBundle(_options, bundle) {
      const visited = new Set();
      const inspect = chunk => {
        if (!chunk || chunk.type !== 'chunk' || visited.has(chunk.fileName)) return;
        visited.add(chunk.fileName);
        if (/^vendor-(three-|motion)/.test(chunk.name)) this.error('First-screen static dependency: ' + chunk.fileName);
        chunk.imports.forEach(name => inspect(bundle[name]));
      };
      Object.values(bundle).filter(chunk => chunk.type === 'chunk' && chunk.isEntry).forEach(inspect);
    },
  }],
  server: { host: '127.0.0.1', port: 4285, strictPort: true },
  preview: { host: '127.0.0.1', port: 4285, strictPort: true, allowedHosts: true },
  build: {
    target: 'es2022', sourcemap: false, manifest: true,
    rolldownOptions: {
      output: {
        codeSplitting: {
          groups: [
            { name: 'vendor-react', test: /node_modules[\\/](react|react-dom|scheduler)[\\/]/, priority: 30 },
            { name: 'vendor-motion', test: /node_modules[\\/](motion|framer-motion|motion-dom|motion-utils)[\\/]/, priority: 25 },
            { name: 'vendor-three-core', test: /node_modules[\\/]three[\\/]build[\\/]three\.core\.js/, priority: 20 },
            { name: 'vendor-three-webgl', test: /node_modules[\\/]three[\\/]build[\\/]three\.module\.js/, priority: 20 },
            { name: 'meshopt-decoder', test: /meshopt_decoder\.module\.js$/, priority: 21 },
          ],
        },
      },
      onwarn(warning, defaultHandler) {
        // This is a browser-only SPA; React Server Component boundaries are not used.
        // Keep every other warning visible.
        if (warning.code === 'MODULE_LEVEL_DIRECTIVE' && warning.message.includes('use client')) return;
        defaultHandler(warning);
      },
    },
  },
});
