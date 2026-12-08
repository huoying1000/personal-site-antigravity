import { defineConfig } from 'vite';
import { readFileSync } from 'node:fs';
import { periods, galleryTime, galleryBackground, initGalleryClock } from './src/lighting/gallery-periods.js';
import { realmColors } from './src/theme/palette-runtime.mjs';
import { realmScreen } from './src/realms/v18-routes.mjs';
import { attachPoster, pickPoster } from './src/realms/host/poster.mjs';
import { publicPeople, publicProjection } from './scripts/public-people/vite-plugin.mjs';
import acceptedBaseline from './scripts/public-people/accepted-baseline.json' with { type: 'json' };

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
  const poster = pickPoster(posterManifest, root.dataset.period, matchMedia('(max-width: 760px)').matches);
  if (poster) {
    const link = document.createElement('link');
    link.rel = 'preload'; link.as = 'image'; link.href = poster.src;
    link.fetchPriority = 'high';
    document.head.append(link);
  }
  for (const path of bootFonts) {
    const link = document.createElement('link');
    link.rel = 'preload'; link.as = 'font'; link.type = 'font/woff2'; link.crossOrigin = 'anonymous';
    link.href = './fonts/' + path;
    link.fetchPriority = 'high';
    document.head.append(link);
  }
}

function startPageModules(template) {
  function start() {
    document.head.append(...template.content.querySelectorAll('link'));
    const script = document.createElement('script');
    script.type = 'module';
    script.crossOrigin = 'anonymous';
    script.src = template.content.querySelector('script').src;
    document.head.append(script);
    template.remove();
  }
  if (document.documentElement.hasAttribute('data-v18-realm') && !document.hidden) {
    requestAnimationFrame(() => setTimeout(start, 0));
  } else {
    start();
  }
}

export default defineConfig({
  base: './',
  plugins: [publicPeople({ maxHits: acceptedBaseline.maxHits }), publicProjection(), {
    name: 'gallery-first-paint',
    transformIndexHtml: {
      order:'pre',
      handler(html) {
        const serif = faces['F1-400'].firstScreen;
        const serifFace = `@font-face{font-family:"V18 Serif";font-weight:400;font-display:swap;src:url("./fonts/${serif.path}") format("woff2");unicode-range:${serif.ranges.join(',')}}`;
        const posterManifest = JSON.parse(read('./public/v18/poster/posters.v1.json'));
        const code = [`const periods=${JSON.stringify(periods)};`, galleryTime, galleryBackground, initGalleryClock,
          `const palettes=${JSON.stringify(palettes)};const bootFonts=${JSON.stringify(bootFonts)};`,
          `const posterManifest=${JSON.stringify(posterManifest)};`, pickPoster, attachPoster, realmScreen, applyRealmBoot,
          `initGalleryClock();applyRealmBoot();if(document.documentElement.hasAttribute('data-v18-realm'))window.attachRealmPoster=()=>attachPoster(document.querySelector('[data-v18-poster]'),posterManifest);`].join('\n');
        const poster = 'if(window.attachRealmPoster) window.v18Poster=window.attachRealmPoster();';
        return html.replace('<!-- gallery-clock -->', `<script>{${code}}</script>`)
          .replace('<!-- realm-critical-css -->', () => `<style>${serifFace}\n${read('./src/realms/first-screen.css')}</style>`)
          .replace('<!-- realm-poster -->', () => `<script>{${poster}}</script>`);
      }
    }
  }, {
    name: 'paint-static-realm-before-hydration',
    apply: 'build',
    transformIndexHtml: {
      order: 'post',
      handler(html) {
        // Move Vite's own entry and preload hints together. Its import graph,
        // crossorigin mode and deployment-relative asset URLs stay intact.
        const modules = [];
        const page = html.replace(/<script type="module"[^>]* src="[^"]+"[^>]*><\/script>|<link rel="modulepreload"[^>]*>/g, tag => {
          modules.push(tag);
          return '';
        });
        if (modules.filter(tag => tag.startsWith('<script')).length !== 1) throw Error('Expected one page entry');
        return page.replace('</body>', () => `<template id="page-modules">${modules.join('')}</template><script>(${startPageModules})(document.getElementById('page-modules'))</script></body>`);
      },
    },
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
