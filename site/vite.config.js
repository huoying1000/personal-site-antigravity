import { defineConfig } from 'vite';

export default defineConfig({
  base: './',
  server: { host: '127.0.0.1', port: 4285, strictPort: true },
  preview: { host: '127.0.0.1', port: 4285, strictPort: true, allowedHosts: true },
  build: {
    target: 'es2022', sourcemap: false,
    rolldownOptions: {
      onwarn(warning, defaultHandler) {
        // This is a browser-only SPA; React Server Component boundaries are not used.
        // Keep every other warning visible.
        if (warning.code === 'MODULE_LEVEL_DIRECTIVE' && warning.message.includes('use client')) return;
        defaultHandler(warning);
      },
    },
  },
});
