"""Public DOM routes, responsive measurements and opt-in fault checks."""

from urllib.parse import unquote, urljoin, urlsplit


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def shown(page, selector):
    node = page.locator(selector).first
    node.wait_for(state="visible")
    return node


def entry(name):
    return f'[data-desk-entry="{name}"]'


def settled_home(page):
    page.locator(".desk-frame:is([data-mode=ready],[data-mode=fallback])").wait_for(timeout=30000)


def hash_is(page, value):
    actual = unquote(urlsplit(page.url).fragment)
    require(actual == value, f"Expected #{value}, observed #{actual}")


def focus_is(page, selector):
    page.wait_for_function("s => document.activeElement.matches(s)", arg=selector)


def buffer(page, selector):
    size = shown(page, selector).evaluate("""c => {
      const gl=c.getContext('webgl2'); return gl ? [gl.drawingBufferWidth,gl.drawingBufferHeight] : [0,0];
    }""")
    require(min(size) > 0, f"Empty {selector} drawing buffer {size}")
    return size


def entries(audit, detail):
    destinations = {"story": '.reader-panel[data-story-id=P110]', "people": ".together-space",
                    "work": ".content-row"}
    for width in (1440, 390):
        detail[str(width)] = {}
        for name, dest in destinations.items():
            with audit.page(width) as page:
                audit.goto(page)
                settled_home(page)
                button = shown(page, entry(name))
                rect = button.bounding_box()
                in_view = button.evaluate("""b => {const r=b.getBoundingClientRect();
                  return r.bottom > 0 && r.top < innerHeight && r.right > 0 && r.left < innerWidth;}""")
                detail[str(width)][name] = {"rect": rect, "inViewport": in_view}
                require(in_view, f"{width} {name} entry outside viewport")
                (button.tap if width == 390 else button.click)()
                shown(page, dest)
                detail[str(width)][name]["destination"] = unquote(urlsplit(page.url).fragment)


def story_trip(audit, detail, story, alias, date, title):
    first = story == "P110"
    trigger = entry("story") if first else f".fragment[data-story-id={story}]"
    with audit.page(390) as page:
        audit.goto(page, "" if first else "fragments")
        if first:
            settled_home(page)
        shown(page, trigger).tap()
        shown(page, f".reader-panel[data-story-id={story}] #reader-body")
        hash_is(page, "story=" + story)
        copy = page.locator(".reader-copy")
        link = page.locator(".story-map-link")
        if first:
            detail["requestedScroll"] = copy.evaluate("""e => {
              const target=Math.min(126,e.scrollHeight-e.clientHeight);
              e.scrollTo({top:target,behavior:'instant'}); return target;
            }""")
            require(detail["requestedScroll"] > 0, "Reader has no scroll range for P110 restoration")
        # Capture the position at contact, including any scroll needed to expose the actual button.
        link.evaluate("""b => b.addEventListener('touchstart', () => {
          window.auditBeforeScroll=b.closest('.reader-copy').scrollTop;
        }, {once:true,passive:true})""")
        link.scroll_into_view_if_needed()
        box = link.bounding_box()
        require(box and box["width"] > 0 and box["height"] > 0, "Story association link has empty rect")
        page.touchscreen.tap(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
        detail["beforeScroll"] = page.evaluate("window.auditBeforeScroll")
        require(detail["beforeScroll"] is not None, "No touchstart on the story association")
        if first:
            require(detail["beforeScroll"] > 0, "P110 left at scrollTop=0")
        heading = shown(page, ".map-header h4").inner_text()
        hash_is(page, "/people/" + alias)
        require(heading == alias, f"Expected {alias}, observed {heading}")
        row = shown(page, '[data-map-item][aria-current="true"]')
        actual = [row.locator("span").first.inner_text(), row.locator("strong").inner_text()]
        detail.update(alias=heading, selectedEvent=actual)
        require(actual == [date, title], f"Wrong event anchor: {actual}, expected {[date,title]}")
        shown(page, "[data-map-back]").tap()
        if first:
            focus_is(page, ".story-map-link")
            detail["afterScroll"] = copy.evaluate("e => e.scrollTop")
            detail["linkFocused"] = True
            require(abs(detail["afterScroll"] - detail["beforeScroll"]) <= 4,
                    f"P110 scroll changed from {detail['beforeScroll']} to {detail['afterScroll']}")
            page.locator(".close-reader").tap()
        else:
            # First returned reader frame: one physical-coordinate tap, without actionability retries.
            point = page.wait_for_function("""() => {
              const b=document.querySelector('.reader-overlay:not([inert]) .close-reader');
              if (!b || location.hash !== '#story=P105') return false;
              const r=b.getBoundingClientRect(), x=r.x+r.width/2, y=r.y+r.height/2;
              return {x,y,hit:b.contains(document.elementFromPoint(x,y)),at:performance.now()};
            }""").json_value()
            detail["immediateClose"] = point
            page.touchscreen.tap(point["x"], point["y"])
            require(point["hit"], f"P105 close button obscured on return at {point}")
        page.locator(".reader-overlay").wait_for(state="detached")
        focus_is(page, trigger)
        detail.update(originFocused=trigger, returnedHash=unquote(urlsplit(page.url).fragment))


def p110(audit, detail):
    story_trip(audit, detail, "P110", "人物052", "2026-10-29", "活动计分网页与规则确认")


def p105(audit, detail):
    story_trip(audit, detail, "P105", "人物005", "2026-06-22", "整理高校排名表并聊到拼积木")


def rooms(audit, detail):
    with audit.page() as page:
        audit.goto(page, "spaces")
        if page.locator(".room-launch").is_visible():
            page.locator(".room-launch").click()
        shown(page, '.room-stage[data-status="ready"]')
        detail["canvasBuffer"] = buffer(page, ".room-canvas")
        detail["opened"] = {}
        for target in ("make", "now", "interest", "thought", "together", "unfinished"):
            button = page.locator(f'[data-room-hotspot="{target}"]')
            label = button.evaluate("b => b.firstChild.textContent")
            button.click()
            reader = shown(page, '.spaces-space-head [data-room-reader]')
            page.wait_for_function("""label => document.querySelector('[data-room-reader]')?.textContent.includes(label)
               && document.querySelector('.room-stage').dataset.phase==='reading'""", arg=label)
            detail["opened"][target] = reader.inner_text()
            page.locator(".room-caption").get_by_role("button", name="← 回到全景", exact=True).click()
            shown(page, '.room-stage[data-phase="overview"]')


def fragments(audit, detail):
    with audit.page() as page:
        audit.goto(page, "fragments")
        shown(page, ".fragment[data-story-id]")
        shown(page, ".sticker[data-story-id=P102]")
        detail["overlapsPx2"] = page.evaluate("""() => {
          const cards=[...document.querySelectorAll('.fragment, .sticker, .atlas-panel')];
          const pairs=[];
          for (const [i,a] of cards.entries()) for (const b of cards.slice(i+1)) {
            const x=a.getBoundingClientRect(), y=b.getBoundingClientRect();
            const area=Math.max(0,Math.min(x.right,y.right)-Math.max(x.left,y.left)) *
                       Math.max(0,Math.min(x.bottom,y.bottom)-Math.max(x.top,y.top));
            if (area) pairs.push({a:a.dataset.storyId||a.className,b:b.dataset.storyId||b.className,area});
          }
          return pairs;
        }""")
        nav = page.locator(".fragments-header nav")
        nav.get_by_role("button", name="目录", exact=True).click()
        shown(page, ".story-index [data-story-id=P105]")
        detail["indexCards"] = page.locator(".story-index [data-story-id]").count()
        nav.get_by_role("button", name="散页", exact=True).click()
        shown(page, ".sticker[data-story-id=P102]")


def book(audit, detail):
    with audit.page() as page:
        audit.goto(page, "fragments")
        shown(page, ".fragments-header")
        button = page.locator(".book-preview-trigger")
        detail["triggerPresent"] = button.count() > 0
        if not detail["triggerPresent"]:
            detail["observation"] = "本版本散页无独立预览入口"
            return
        button.click()
        shown(page, '.book-preview[open] [data-book-status=ready]')
        detail["canvasBuffer"] = buffer(page, ".book-preview-canvas")
        page.locator(".book-preview-close").click()
        page.locator(".book-preview[open]").wait_for(state="hidden")
        shown(page, ".fragments-header")


def content(audit, detail):
    with audit.page() as page:
        audit.goto(page, "/content")
        row = shown(page, ".content-row")
        piece = row.get_attribute("data-piece-id")
        row.click()
        shown(page, ".content-reading .content-body p")
        hash_is(page, "/content/" + piece)
        detail["opened"] = piece
        page.locator(".content-reading-top .content-back").click()
        shown(page, f'.content-row[data-piece-id="{piece}"]')
        hash_is(page, "/content")


def search(audit, detail):
    with audit.page() as page:
        audit.goto(page)
        shown(page, ".cover-search").click()
        shown(page, ".search-panel input").fill("人物052")
        result = page.locator(".search-item-title").filter(has_text="人物052").first
        result.wait_for()
        detail["result"] = result.inner_text()
        page.keyboard.press("Escape")
        page.locator(".search-panel").wait_for(state="hidden")


def ask(audit, detail):
    with audit.page() as page:
        audit.goto(page, ask="1")
        shown(page, entry("story"))
        launch = page.locator("[data-ask-launch]")
        require(launch.count() == 1, "Rendered ?ask=1 home has no unique [data-ask-launch] button")
        launch.click()
        shown(page, "#ask-query").fill("活动计分规则")
        page.locator("[data-ask-submit]").click()
        detail["result"] = shown(page, "[data-ask-result] strong").inner_text()
        page.locator("[data-ask-close]").click()
        page.locator("[data-ask-dialog]").wait_for(state="hidden")


def deep_links(audit, detail):
    for fragment, selector, expected in (
            ("story=P110", ".reader-panel[data-story-id=P110] #reader-title", "先把问题问清楚"),
            ("space=make", ".spaces-space-head h3", "动手"),
            ("/people/人物052", ".person-page h3", "人物052"),
            ("/content", ".content-row .content-row-main", "")):
        with audit.page(390) as page:
            audit.goto(page, fragment)
            text = shown(page, selector).inner_text().strip()
            detail[fragment] = text
            require(text and expected in text, f"Expected {selector} containing {expected}, observed {text}")
            hash_is(page, fragment)


def measure(page, selector):
    return shown(page, selector).evaluate("""root => {
      const seen=[];
      for (const el of root.querySelectorAll('button, summary, a[href], select, input')) {
        if(el.disabled || el.closest('[inert]') || getComputedStyle(el).visibility !== 'visible') continue;
        const r=el.getBoundingClientRect();
        if(!r.width || !r.height || r.bottom<=0 || r.right<=0 || r.left>=innerWidth || r.top>=innerHeight) continue;
        const x=(Math.max(0,r.left)+Math.min(innerWidth,r.right))/2;
        const y=(Math.max(0,r.top)+Math.min(innerHeight,r.bottom))/2;
        if(!el.contains(document.elementFromPoint(x,y))) continue;
        seen.push({label:el.getAttribute('aria-label')||el.innerText||el.name,element:el.tagName,
                   width:r.width,height:r.height});
      }
      return {innerWidth,scrollWidth:document.documentElement.scrollWidth,
              visibleControls:seen.length,under44:seen.filter(r=>r.width<44 || r.height<44)};
    }""")


def layout(audit, detail, width):
    with audit.page(width) as page:
        audit.goto(page)
        settled_home(page)
        detail["home"] = measure(page, ".desk-home")
        page.locator(entry("story")).click()
        shown(page, "#reader-body")
        # Wait for the opening transform to settle before measuring CSS touch targets.
        page.locator(".close-reader").click(trial=True)
        detail["reader"] = measure(page, ".reader-panel")
        for state, values in detail.items():
            require(values["visibleControls"] > 0, f"No visible {state} controls at {width}")
            require(values["scrollWidth"] <= values["innerWidth"], f"{state} has horizontal overflow: {values}")


def reduced(audit, detail):
    with audit.page(390, reduced=True) as page:
        audit.goto(page)
        shown(page, ".desk-frame[data-mode=poster] picture")
        detail["reducedMotion"] = page.evaluate("matchMedia('(prefers-reduced-motion:reduce)').matches")
        require(detail["reducedMotion"], "Media emulation failed")
        page.locator(entry("story")).tap()
        shown(page, ".reader-panel[data-story-id=P110] #reader-body")


def no_webgl(audit, detail):
    init = """const original=HTMLCanvasElement.prototype.getContext;
      HTMLCanvasElement.prototype.getContext=function(type,...args) {
        if (['webgl','webgl2','experimental-webgl'].includes(type)) return null;
        return original.call(this,type,...args);
      };"""
    with audit.page(390, init=init, fault="webgl") as page:
        audit.goto(page)
        shown(page, ".desk-frame[data-mode=fallback]")
        shown(page, ".desk-retry")
        page.locator(entry("story")).tap()
        shown(page, ".reader-panel[data-story-id=P110] #reader-body")
        detail["homeFallback"] = "poster + story"
        audit.goto(page, "spaces")
        shown(page, ".room-launch").tap()
        message = shown(page, '.room-stage:not([data-status=ready]):not([data-status=loading]) .room-message')
        detail["roomFallback"] = message.inner_text()
        page.locator("[data-room-hotspot=make]").tap()
        shown(page, "[data-room-reader]")
        require("动手" in page.locator("[data-room-reader]").inner_text(), "Missing room fallback text")


def broken_image(audit, detail):
    with audit.page(390, fault="image") as page:
        image_url = urljoin(audit.args.url, "images/illustrations/card-P105.svg")
        page.audit_image_url = image_url
        def missing(route):
            detail["injected404"] = route.request.url
            route.fulfill(status=404, content_type="text/plain", body="image unavailable")
        page.route(image_url, missing)
        audit.goto(page, "story=P105")
        shown(page, ".reader-panel .photo-fallback")
        body = shown(page, ".reader-panel[data-story-id=P105] #reader-body").inner_text().strip()
        detail["bodyCharacters"] = len(body)
        require(body and detail.get("injected404") == image_url, "Expected readable story after injected image 404")


def silent(audit, detail):
    init = """window.auditAudio = {initialStorage:localStorage.length,events:[]};
      for (const [proto,key] of [[HTMLMediaElement.prototype,'play'],
                                  [AudioBufferSourceNode.prototype,'start'],[OscillatorNode.prototype,'start']]) {
        const fn=proto[key];
        proto[key]=function(...args){window.auditAudio.events.push(key);return fn.apply(this,args);};
      }
      document.addEventListener('playing',()=>window.auditAudio.events.push('playing'),true);"""
    with audit.page(390, init=init) as page:
        audit.goto(page)
        settled_home(page)
        page.wait_for_timeout(1500)  # Observe idle autoplay after the first scene, without a visitor gesture.
        detail.update(page.evaluate("window.auditAudio"))
        detail["windowEndMs"] = page.evaluate("performance.now()")
        require(detail["initialStorage"] == 0 and not detail["events"], f"Unexpected first-visit audio: {detail}")


def atmosphere(audit, detail):
    with audit.page(1440, init="localStorage.setItem('v11:lighting-mode:1', 'day');") as page:
        audit.goto(page)
        settled_home(page)
        frame = page.locator(".desk-frame")
        detail["normalAtmosphere"] = frame.get_attribute("data-atmosphere")
        animated = page.locator(".desk-canvas").evaluate("c => !!c.d2Inspect?.info().atmosphere")
        def sample():
            return frame.evaluate("e => [Number(e.dataset.frameCount), performance.now()]")
        f0, t0 = sample()
        page.wait_for_timeout(1200)
        f1, t1 = sample()
        cadence = (f1-f0)*1000/(t1-t0)
        detail.update(idleFrameCount=[f0, f1], idleHz=cadence, gpuAtmosphere=animated)
        require(detail["normalAtmosphere"] == "on" and f0 > 0 and
                (0 < cadence <= 31 if animated else f0 == f1), f"Unexpected idle cadence: {detail}")
        # Reading overlay gate
        page.locator(entry("story")).click()
        shown(page, "#reader-body")
        detail["readingAtmosphere"] = frame.get_attribute("data-atmosphere")
        require(detail["readingAtmosphere"] == "off", f"Atmosphere stayed on during reading: {detail}")
        page.locator(".close-reader").click()
        page.locator(".reader-overlay").wait_for(state="detached")
        # Low quality gate
        page.locator(".a2-settings summary").click()
        page.locator('select[aria-label="场景画质"]').select_option("low")
        detail["lowQualityAtmosphere"] = frame.get_attribute("data-atmosphere")
        require(detail["lowQualityAtmosphere"] == "off", f"Atmosphere stayed on at low quality: {detail}")
        page.wait_for_function("""() => {
          const c=document.querySelector('.desk-canvas');
          const pose=JSON.parse(c?.dataset.foldFrame || '{}');
          return pose.phase==='idle' && pose.angle===0;
        }""")
        page.wait_for_timeout(150)
        low_start, _ = sample()
        page.wait_for_timeout(400)
        low_end, _ = sample()
        detail["lowIdleFrames"] = low_end-low_start
        require(low_start == low_end, f"Low tier kept rendering: {detail}")
        page.locator('select[aria-label="场景画质"]').select_option("default")
        # Hidden tab gate
        detail["hiddenAtmosphere"] = page.evaluate("""() => {
          Object.defineProperty(document, 'hidden', { configurable: true, get: () => true });
          document.dispatchEvent(new Event('visibilitychange'));
          return new Promise(r => setTimeout(() => {
            r(document.querySelector('.desk-frame')?.getAttribute('data-atmosphere'));
          }, 60));
        }""")
        require(detail["hiddenAtmosphere"] == "off", f"Atmosphere stayed on when hidden: {detail}")
    with audit.page(1440, reduced=True) as page:
        audit.goto(page)
        shown(page, ".desk-frame")
        detail["reducedAtmosphere"] = page.locator(".desk-frame").get_attribute("data-atmosphere")
        detail["reducedDisplay"] = page.locator(".desk-atmosphere").evaluate("e => getComputedStyle(e).display")
        require(detail["reducedAtmosphere"] == "off" and detail["reducedDisplay"] == "none",
                f"Atmosphere not disabled under reduced-motion: {detail}")


ROUTES = dict(R1=entries, R2=p110, R3=p105, R4=rooms, R5=fragments, R6=book,
              R7=content, R8=search, R9=ask, R10=deep_links, R11=atmosphere)
FAULTS = {"F1-reduced-motion": reduced, "F2-no-webgl": no_webgl,
          "F3-image-404": broken_image, "F4-first-visit-audio": silent}
