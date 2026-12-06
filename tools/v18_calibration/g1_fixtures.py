"""Known G1 samples served only into a private browser context."""
import asyncio

POSTER_DELAY_MS = 1500
LONG_TASK_MS = 300

# Two known long tasks make one additional long task cross the NET-A limit.
HTML = """<!doctype html><meta charset="utf-8"><title>G1 calibration</title>
<style>body{background:#e5dac6} img,canvas{width:320px;height:180px}</style>
<nav data-focus-key="study-objects"><button>Open</button></nav>
<img data-v18-poster src="/__g1__/poster.svg" width="320" height="180" alt="">
<canvas width="320" height="180" hidden></canvas>
<script>
const busy = (ms) => { const until = performance.now() + ms; while (performance.now() < until) {} };
setTimeout(() => busy(65), 480);
setTimeout(() => busy(65), 680);
const poster = document.querySelector('img');
poster.decode().then(() => setTimeout(() => {
  const canvas = document.querySelector('canvas');
  const gl = canvas.getContext('webgl2');
  if (!gl) return;
  gl.clearColor(0.2, 0.4, 0.6, 1);
  gl.clear(gl.COLOR_BUFFER_BIT);
  canvas.hidden = false;
  canvas.dataset.v18FirstFrame = '';
  poster.style.visibility = 'hidden';
}, 440)).catch(() => {});
</script>"""
SVG = '<svg xmlns="http://www.w3.org/2000/svg" width="320" height="180"><rect width="320" height="180" fill="#735836"/></svg>'


async def install(page, fault):
    async def handle(route):
        if route.request.resource_type == "image":
            if fault == "poster":
                await asyncio.sleep(POSTER_DELAY_MS / 1000)
            await route.fulfill(content_type="image/svg+xml", body=SVG)
        else:
            injection = f"<script>setTimeout(() => busy({LONG_TASK_MS}), 920)</script>"
            await route.fulfill(content_type="text/html", body=HTML + (injection if fault == "long" else ""))

    await page.route("**/__g1__/**", handle)


MANIFEST_BUILD = r"""
import { build } from 'vite';
const [outDir, fault] = process.argv.slice(1);
await build({
  logLevel: 'error',
  plugins: fault === 'bad' ? [{
    name: 'g1-static-three-fixture',
    enforce: 'pre',
    transform(code, id) {
      if (id.replaceAll('\\', '/').endsWith('/src/main.jsx')) {
        return "import { Scene as G1Scene } from 'three';\n" + code +
          "\nglobalThis.__g1StaticThree = G1Scene;";
      }
    },
  }] : [],
  build: { outDir, manifest: true, copyPublicDir: false },
});
"""
