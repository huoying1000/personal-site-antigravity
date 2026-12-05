import { defineConfig } from 'vite';
import { periods, galleryTime, galleryBackground, initGalleryClock } from './src/lighting/gallery-periods.js';

export default defineConfig({
  base: './',
  plugins: [{
    name: 'gallery-first-paint',
    transformIndexHtml: {
      order:'pre',
      handler(html) {
        const code = [`const periods=${JSON.stringify(periods)};`, galleryTime, galleryBackground, initGalleryClock,
          'initGalleryClock();'].join('\n');
        return html.replace('<!-- gallery-clock -->', `<script>${code}</script>`);
      }
    }
  }],
  server: { host: '127.0.0.1', port: 4285, strictPort: true },
  preview: { host: '127.0.0.1', port: 4285, strictPort: true, allowedHosts: true },
  build: {
    target: 'es2022', sourcemap: false,
    rolldownOptions: {
      output: {
        codeSplitting: {
          groups: [
            { name: 'vendor-react', test: /node_modules[\\/](react|react-dom|scheduler)[\\/]/, priority: 30 },
            { name: 'vendor-motion', test: /node_modules[\\/](motion|framer-motion|motion-dom|motion-utils)[\\/]/, priority: 25 },
            { name: 'vendor-three-core', test: /node_modules[\\/]three[\\/]build[\\/]three\.core\.js/, priority: 20 },
            { name: 'vendor-three-webgl', test: /node_modules[\\/]three[\\/]build[\\/]three\.module\.js/, priority: 20 },
            { name: 'meshopt-decoder', test: /meshopt_decoder\.module\.js$/, priority: 21 },
            { name: 'vendor-three-addons', test: /node_modules[\\/]three[\\/]examples[\\/]/, priority: 15 },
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
