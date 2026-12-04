"""Desk captures use device pixels throughout. Coordinates are relative to the desk scene."""

from io import BytesIO


VIEWPORTS = {1440: (900, 2), 390: (844, 3), 360: (740, 3)}
MINUTES = {"day": 930, "night": 1320}
CROP = "crop_390_night_560x380.png"


def screenshot(page, path, width):
    from PIL import Image

    data = page.screenshot(path=path, animations="disabled", timeout=60000, scale="device")
    with Image.open(BytesIO(data)) as source:
        image = source.convert("RGB")
    height, dpr = VIEWPORTS[width]
    if image.size != (width * dpr, height * dpr):
        raise ValueError(f"Unexpected native frame dimensions {image.size}")
    return image


def regions(frame, dpr):
    # Blank paper just to the right of the binding, clear of the card and entry labels.
    def point(x, y):
        return (round((frame["x"] + x * frame["width"]) * dpr),
                round((frame["y"] + y * frame["height"]) * dpr))
    paper = (*point(.515, .51), *point(.55, .545))
    cx, cy = point(.62, .55)
    return paper, (cx - 280, cy - 190, cx + 280, cy + 190)


def extract(image, box):
    left, top, right, bottom = box
    if not (0 <= left < right <= image.width and 0 <= top < bottom <= image.height):
        raise ValueError(f"Region {box} falls outside frame {image.size}")
    return image.crop(box)


def paper_stats(before, ready, box):
    from PIL import ImageStat

    initial, final = [ImageStat.Stat(extract(image, box)).mean for image in (before, ready)]
    delta = [abs(a - b) for a, b in zip(initial, final)]
    return dict(posterMeanRgb=initial, readyMeanRgb=final, absChannelDelta=delta,
                paperRgbDelta=sum(delta) / 3)


def visual(audit, detail, width, clock, *, baseline=False):
    base = audit.args.baseline_url if baseline else audit.args.url
    height, dpr = VIEWPORTS[width]
    prefix = ("baseline_" if baseline else "") + f"home_{width}_{clock}"
    init = f"localStorage.setItem('v11:lighting-mode:1', '{clock}');"
    if not baseline:
        # The site's existing pre-mount gate preserves the actual poster in the same document.
        init += """const gate = new Promise(resolve => window.auditReleaseDesk = resolve);
                   window.v15A1Gate = () => { window.auditDeskWaiting = true; return gate; };"""
    detail.update(viewport=[width, height], dpr=dpr, minute=MINUTES[clock])
    with audit.page(width, base=base, init=init) as page:
        audit.goto(page, base=base)
        frame = page.locator(f'.desk-frame[data-poster-minute="{MINUTES[clock]}"]')
        frame.wait_for()
        poster = frame.locator(f'img[data-d2-poster="{clock}"]')
        page.wait_for_function("""clock => {
          const p = document.querySelector('img[data-d2-poster="'+clock+'"]');
          return p && p.complete && p.naturalWidth > 0;
        }""", arg=clock)
        page.evaluate("document.fonts.ready")
        detail["poster"] = poster.evaluate("p => ({url:p.currentSrc,width:p.naturalWidth,height:p.naturalHeight})")
        paper, _ = regions(frame.bounding_box(), dpr)
        if not baseline:
            page.wait_for_function("window.auditDeskWaiting === true")
            if frame.get_attribute("data-mode") != "poster" or not poster.is_visible():
                raise ValueError("Expected a visible initial poster")
            poster_path = audit.out / f"{prefix}_poster.png"
            before = screenshot(page, poster_path, width)
            detail.update(posterFrame=poster_path.name, paperRectPx=paper)
            page.evaluate("window.auditDeskStart = performance.now(); window.auditReleaseDesk()")

        page.wait_for_function("""() => {
          const f = document.querySelector('.desk-frame'), c = f?.querySelector('canvas');
          return f?.dataset.mode === 'ready' && c?.width > 0 && c.height > 0 &&
            +getComputedStyle(c).opacity >= .999 &&
            (getComputedStyle(f.querySelector('picture')).visibility === 'hidden' ||
             +getComputedStyle(f.querySelector('picture')).opacity === 0);
        }""", timeout=60000)
        detail.update(frame.evaluate("""f => {
          const c = f.querySelector('canvas'), n = performance.getEntriesByType('navigation')[0];
          const gl = c.getContext('webgl2'), ext = gl?.getExtension('WEBGL_debug_renderer_info');
          return {canvasBuffer:gl ? [gl.drawingBufferWidth,gl.drawingBufferHeight] : [0,0],
            canvasIntrinsic:[c.width,c.height], gpu:gl?.getParameter(ext?.UNMASKED_RENDERER_WEBGL ?? gl.RENDERER),
            sceneStats:{...f.dataset}, domContentLoadedMs:n.domContentLoadedEventEnd,
            observedReadyAfterGateMs:window.auditDeskStart == null ? null : performance.now()-window.auditDeskStart};
        }"""))
        if min(detail["canvasBuffer"]) <= 0:
            raise ValueError("Ready desk has no WebGL drawing buffer")
        final_paper, final_crop = regions(frame.bounding_box(), dpr)
        if final_paper != paper and not baseline:
            raise ValueError(f"Paper region moved before ready: {paper} -> {final_paper}")
        path = audit.out / f"{prefix}.png"
        ready = screenshot(page, path, width)
        detail["readyFrame"] = path.name
        if not baseline:
            detail.update(paper_stats(before, ready, paper))
        if width == 390 and clock == "night":
            name = ("baseline_" if baseline else "") + CROP
            extract(ready, final_crop).save(audit.out / name)
            detail.update(crop=name, cropRectPx=final_crop)


def compare_crops(audit, detail):
    if audit.report["checks"]["visual-390-night"]["status"] != "PASS":
        raise ValueError("Candidate night capture failed in this run")
    visual(audit, detail, 390, "night", baseline=True)
    name = "compare_390_night_560x380.png"
    stitch(audit.out / ("baseline_" + CROP), audit.out / CROP, audit.out / name)
    detail.update(comparison=name, left="baseline", right="candidate")


def stitch(baseline, candidate, output):
    from PIL import Image

    result = Image.new("RGB", (1120, 380))
    for offset, name in ((0, baseline), (560, candidate)):
        with Image.open(name) as part:
            if part.size != (560, 380):
                raise ValueError(f"Invalid crop dimensions for {name}: {part.size}")
            result.paste(part, (offset, 0))
    result.save(output)
