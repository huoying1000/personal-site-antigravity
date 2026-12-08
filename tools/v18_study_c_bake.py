"""20.1b study-c lightmap bake: real-GPU Chromium bakes sun visibility (R) and ambient occlusion (B) in the UV2 atlas the runtime derives
(site/src/realms/study-c/lightmap.mjs, deterministic), then writes WebP lightmaps.
  lightmap-one.webp         R = sun visibility for the reference direction (afternoon), B = AO          (single-map plan)
  lightmap-<period>.webp    R = sun visibility for that period's direction, B = the same AO            (seven-map plan)
Usage: python tools/v18_study_c_bake.py [--size 2048] [--quality 85] [--out site/public/v18/study-c] [--ao 32]"""
import argparse, asyncio, base64, json, mimetypes, sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent))
import v18_rig as rig

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
HTML = """<!doctype html><meta charset=utf-8><script type="importmap">{"imports":{"three":"/node_modules/three/build/three.module.js","three/addons/":"/node_modules/three/examples/jsm/"}}</script><script type=module src="/bake_page.mjs"></script>"""


def sun_dir(position, target):
    d = np.array(position, float) - np.array(target, float)
    return (d / np.linalg.norm(d)).tolist()


def dilate(img, valid, iters=8):
    """Fill texels outside the charts from their neighbours so bilinear filtering and mips never bleed black."""
    img = img.astype(np.float32); valid = valid.copy()
    for _ in range(iters):
        acc = np.zeros_like(img); cnt = np.zeros(valid.shape, np.float32)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dx == 0 and dy == 0: continue
                v = np.roll(np.roll(valid, dy, 0), dx, 1); a = np.roll(np.roll(img, dy, 0), dx, 1)
                acc += a * v[..., None]; cnt += v
        fill = (~valid) & (cnt > 0)
        img[fill] = acc[fill] / cnt[fill][:, None]; valid = valid | fill
    return img


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--size", type=int, default=2048); ap.add_argument("--quality", type=int, default=85)
    ap.add_argument("--ao", type=int, default=32); ap.add_argument("--aomax", type=float, default=.7)
    ap.add_argument("--depth", type=int, default=4096)
    ap.add_argument("--out", default=str(SITE / "public/v18/study-c"))
    ap.add_argument("--export-atlas", default="", help="write the runtime atlas (world positions, normals, UV2) as JSON for the Blender baker and stop")
    ap.add_argument("--only", default="", help="also bake the per-period sun maps of these periods (comma list; the 20.1b trial baked all seven and rejected them)")
    a = ap.parse_args()
    rig.env()
    from playwright.async_api import async_playwright
    scene = json.loads((SITE / "public/v18/study-c/scene.json").read_text(encoding="utf8"))
    target = scene["lights"]["sun"]["target"]
    dirs = {p: sun_dir(v["sun"]["position"], target) for p, v in scene["periods"].items()}
    ref = dirs["afternoon"]
    want = {"one": ref}
    for p, d in dirs.items():
        if a.only and p in a.only.split(","): want[p] = d
    async with async_playwright() as pw:
        browser = await rig.launch(pw)
        page = await browser.new_page()

        async def serve(route):
            u = route.request.url.split("://", 1)[1].split("/", 1)[1].split("?")[0]
            if u in ("", "bake.html"): return await route.fulfill(body=HTML, content_type="text/html")
            if u == "bake_page.mjs": f = ROOT / "tools/study_c_bake/bake_page.mjs"
            elif u.startswith("node_modules/"): f = SITE / u
            elif u.startswith("src/"): f = SITE / u
            elif u.startswith("v18/"): f = SITE / "public" / u
            else: return await route.fulfill(status=404, body="")
            if not f.is_file(): return await route.fulfill(status=404, body="")
            await route.fulfill(body=f.read_bytes(), content_type="text/javascript" if f.suffix in (".mjs", ".js") else (mimetypes.guess_type(f.name)[0] or "application/octet-stream"))
        await page.route("http://bake.test/**", serve)
        page.on("console", lambda m: print("[page]", m.text) if m.type in ("error", "warning", "log") else None)
        page.on("pageerror", lambda e: print("[pageerror]", e))
        await page.goto("http://bake.test/bake.html")
        await page.wait_for_function("window.bakeReady === true", timeout=20000)
        print("renderer:", await rig.renderer_info(page))
        if a.export_atlas:
            ex = await page.evaluate("cfg => window.exportAtlas(cfg)", {"size": a.size, "glb": "/v18/study-c/study-c.glb", "fg": scene["nodes"]["foreground"] + ["Lamp_Shade"]})
            Path(a.export_atlas).parent.mkdir(parents=True, exist_ok=True); Path(a.export_atlas).write_text(json.dumps(ex), encoding="utf8")
            print("atlas exported:", a.export_atlas, len(ex["meshes"]), "meshes"); await browser.close(); return
        cfg = {"size": a.size, "glb": "/v18/study-c/study-c.glb", "fg": scene["nodes"]["foreground"] + ["Lamp_Shade"], "sunDirs": want, "aoCount": a.ao, "aoMax": a.aomax,
               "depthRes": a.depth, "center": [0, 1.5, -.5], "extent": 4.4}
        res = await page.evaluate("cfg => window.bake(cfg)", cfg)
        await browser.close()
    S = a.size
    dec = lambda s: np.frombuffer(base64.b64decode(s), np.uint8).reshape(S, S)
    B, BA = dec(res["ao"]["B"]), dec(res["ao"]["A"]) > 0
    cb = int(res["constBlock"]); const = np.zeros((S, S), bool)
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    meta = {"atlas": res["atlas"], "files": {}}
    for pid, v in res["sun"].items():
        R, RA = dec(v["R"]), dec(v["A"]) > 0
        img = np.stack([R, np.zeros_like(R), B], -1); valid = RA & BA
        # constant block (foreground bookcase texel): sun visibility 1, AO 0.8
        s = int(res["atlas"]["constUV"][0] * S) - cb // 2
        img[:cb + 2, :cb + 2] = (255, 0, 204); valid[:cb + 2, :cb + 2] = True
        img = dilate(img, valid)
        img = np.flipud(img).clip(0, 255).astype(np.uint8)  # readPixels row 0 is v = 0; the file has v = 1 at the top
        f = out / f"lightmap-{pid}.webp"
        Image.fromarray(img).save(f, "WEBP", quality=a.quality, method=6)
        meta["files"][pid] = f.stat().st_size
        print(pid, f.stat().st_size, "bytes")
    pass
    print(json.dumps(res["atlas"]))

asyncio.run(main())
