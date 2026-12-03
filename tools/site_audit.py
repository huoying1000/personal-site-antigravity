"""Loopback production audit. Run python -X utf8 tools/site_audit.py --help."""

import argparse
import json
import os
import platform
import shutil
import sys
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from time import monotonic
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from site_audit_routes import FAULTS, ROUTES, layout
from site_audit_visual import VIEWPORTS, compare_crops, visual


class EnvironmentBlocked(RuntimeError):
    pass


def local_url(value):
    url = urlsplit(value)
    if (url.scheme not in ("http", "https") or url.hostname not in
            ("localhost", "127.0.0.1", "::1") or url.username or url.password):
        raise argparse.ArgumentTypeError("Use a loopback HTTP(S) preview URL")
    return urlunsplit(url._replace(fragment=""))


def origin(value):
    url = urlsplit(value)
    return url.scheme, url.hostname, url.port or (443 if url.scheme == "https" else 80)


def launch(chromium, executable):
    flags = ["--enable-webgl", "--enable-unsafe-swiftshader"]
    if sys.platform.startswith("linux"):
        flags.extend(["--use-gl=angle", "--use-angle=swiftshader"])
    if executable:
        return chromium.launch(executable_path=executable, args=flags), str(executable)
    attempts = []
    candidates = [None, chromium.executable_path]
    for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "msedge"):
        if path := shutil.which(name):
            candidates.append(path)
    if os.name == "nt":
        for variable in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA"):
            if root := os.environ.get(variable):
                for suffix in ("Google/Chrome/Application/chrome.exe", "Microsoft/Edge/Application/msedge.exe",
                               "Chromium/Application/chrome.exe"):
                    candidates.append(str(Path(root) / suffix))
    for path in dict.fromkeys(candidates):
        if path and not Path(path).is_file():
            continue
        try:
            return chromium.launch(executable_path=path, args=flags), path or "playwright"
        except Exception as exc:
            attempts.append(f"{path or 'playwright'}: {exc}")
    raise RuntimeError("\n".join(attempts))


class Audit:
    def __init__(self, args):
        self.args = args
        self.out = args.out
        self.browser = None
        self.current = ""
        self.report = {
            "version": "0.2-r1", "startedUtc": datetime.now(timezone.utc).isoformat(),
            "platform": platform.platform(), "url": args.url, "baselineUrl": args.baseline_url,
            "checks": {}, "errors": [], "warnings": [], "expectedFaultDiagnostics": [],
            "pageErrors": [], "externalRequestLog": [], "failedRequests": [],
            "input": "Chromium automation, desktop mouse / emulated mobile touch",
        }

    @contextmanager
    def page(self, width=1440, *, base=None, reduced=False, init=None, fault=None):
        base = base or self.args.url
        height, dpr = VIEWPORTS[width]
        ctx = self.browser.new_context(viewport={"width": width, "height": height},
                                       device_scale_factor=dpr, has_touch=width < 500,
                                       is_mobile=width < 500, service_workers="block",
                                       reduced_motion="reduce" if reduced else "no-preference")
        try:
            ctx.set_default_timeout(12000)
            ctx.set_default_navigation_timeout(30000)
            if init:
                ctx.add_init_script(script=init)
            page = ctx.new_page()
            scope = {"check": self.current, "width": width}
            def record(key, **data):
                self.report[key].append({**scope, **data})

            def external(url):
                return urlsplit(url).scheme in ("http", "https") and origin(url) != origin(base)

            def guard(route):
                if external(route.request.url):
                    route.abort()
                else:
                    route.continue_()

            def request(req):
                if external(req.url):
                    record("externalRequestLog", url=req.url, type=req.resource_type)

            def response(res):
                if res.status >= 400:
                    record("failedRequests", url=res.url, status=res.status)

            def console(msg):
                if msg.type not in ("error", "warning"):
                    return
                url = msg.location.get("url", "")
                expected = (fault == "image" and url == getattr(page, "audit_image_url", None)
                            and "404" in msg.text and "Failed to load resource" in msg.text)
                if fault == "webgl" and "Error creating WebGL context" in msg.text and "THREE" in msg.text:
                    expected = True
                key = "expectedFaultDiagnostics" if expected else ("errors" if msg.type == "error" else "warnings")
                record(key, level=msg.type, text=msg.text, url=url)

            ctx.route("**/*", guard)
            ctx.on("request", request)
            ctx.on("requestfailed", lambda r: record("failedRequests", url=r.url, reason=r.failure))
            ctx.on("response", response)
            page.on("console", console)
            page.on("pageerror", lambda e: record("pageErrors", text=str(e), url=page.url))
            def socket(ws):
                url = urlsplit(ws.url)
                if origin(urlunsplit(url._replace(scheme="https" if url.scheme == "wss" else "http"))) != origin(base):
                    record("externalRequestLog", url=ws.url, type="websocket")
            page.on("websocket", socket)
            yield page
        finally:
            ctx.close()

    def goto(self, page, fragment="", *, base=None, **params):
        url = urlsplit(base or self.args.url)
        query = dict(parse_qsl(url.query, keep_blank_values=True))
        query.update(params)
        target = urlunsplit(url._replace(query=urlencode(query), fragment=fragment))
        try:
            res = page.goto(target, wait_until="domcontentloaded")
        except Exception as exc:
            raise EnvironmentBlocked(f"Navigation to {target} failed: {exc}") from exc
        if res and not res.ok:
            raise RuntimeError(f"HTTP {res.status} {target}")

    def plan(self):
        jobs = []
        if not self.args.routes_only:
            for width in VIEWPORTS:
                for clock in ("day", "night"):
                    jobs.append((f"visual-{width}-{clock}", visual, (width, clock)))
            if self.args.baseline_url:
                jobs.append(("baseline-comparison", compare_crops, ()))
        if not self.args.visual_only:
            jobs.extend((key, fn, ()) for key, fn in ROUTES.items())
            jobs.extend((f"layout-{w}", layout, (w,)) for w in VIEWPORTS)
        if self.args.faults:
            jobs.extend((key, fn, ()) for key, fn in FAULTS.items())
        return jobs

    def run(self):
        start = monotonic()
        jobs = self.plan()
        checks = self.report["checks"]
        for key, _, _ in jobs:
            checks[key] = {"status": "UNTESTED", "detail": {}}
        try:
            from playwright.sync_api import TimeoutError as PlaywrightTimeout, sync_playwright
            if not self.args.routes_only:
                from PIL import Image  # noqa: F401 -- required for this mode
            with sync_playwright() as driver:
                self.browser, self.report["executable"] = launch(driver.chromium, self.args.chromium_executable)
                self.report["browser"] = self.browser.version
                try:
                    for key, fn, args in jobs:
                        self.current = key
                        result = checks[key]
                        mark = monotonic()
                        try:
                            fn(self, result["detail"], *args)
                            for log in ("errors", "pageErrors", "externalRequestLog"):
                                if any(row["check"] == key for row in self.report[log]):
                                    raise AssertionError(f"Unexpected {log}, see diagnostic log")
                            result["status"] = "PASS"
                        except Exception as exc:
                            blocked = isinstance(exc, (EnvironmentBlocked, PlaywrightTimeout)) or not self.browser.is_connected()
                            result.update(status="BLOCKED" if blocked else "FAIL", error=f"{type(exc).__name__}: {exc}")
                        result["durationSec"] = round(monotonic() - mark, 3)
                        print(key, result["status"], flush=True)
                finally:
                    self.browser.close()
        except Exception as exc:
            self.report["setupError"] = f"{type(exc).__name__}: {exc}"
        observed = any(r["status"] in ("PASS", "FAIL") for r in checks.values())
        expected_errors = sum(msg["level"] == "error" for msg in self.report["expectedFaultDiagnostics"])
        self.report.update(consoleErrors=len(self.report["errors"]) if observed else None,
                           rawConsoleErrors=len(self.report["errors"]) + expected_errors if observed else None,
                           externalRequests=len(self.report["externalRequestLog"]) if observed else None,
                           durationSec=round(monotonic() - start, 3))
        blocked = "setupError" in self.report or any(r["status"] == "BLOCKED" for r in checks.values())
        outcome = "BLOCKED" if blocked else (
            "PASS" if all(r["status"] == "PASS" for r in checks.values()) else "FIX")
        self.report["verdict"] = outcome
        self.save()
        print(outcome, self.out / "audit_summary.md")
        return {"BLOCKED": 2, "FIX": 1, "PASS": 0}[outcome]

    def save(self):
        r = self.report
        self.out.mkdir(parents=True, exist_ok=True)
        (self.out / "audit_report.json").write_text(json.dumps(r, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        lines = [f"# 立体手记 · {r['version']} · {r['verdict']}", "", r["url"], "",
                 f"浏览器 {r.get('browser', '未启动')}。", ""]
        if r["consoleErrors"] is not None:
            lines.extend([f"已观测页面有 {r['consoleErrors']} 条意外控制台错误、{len(r['pageErrors'])} 条未捕获异常和 "
                          f"{r['externalRequests']} 条外部请求。", ""])
        if "setupError" in r:
            lines.extend([r["setupError"], ""])
        for name, result in r["checks"].items():
            lines.extend([f"## {name} · {result['status']}", ""])
            if "error" in result:
                lines.extend([result["error"], ""])
            if result["detail"]:
                lines.extend(["```json", json.dumps(result["detail"], ensure_ascii=False, indent=2), "```", ""])
        for name in ("errors", "warnings", "pageErrors", "failedRequests", "externalRequestLog", "expectedFaultDiagnostics"):
            if r[name]:
                lines.extend([f"## {name}", "", "```json", json.dumps(r[name], ensure_ascii=False, indent=2), "```", ""])
        (self.out / "audit_summary.md").write_text("\n".join(lines), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", type=local_url, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--baseline-url", type=local_url)
    parser.add_argument("--chromium-executable", type=Path)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--routes-only", action="store_true")
    group.add_argument("--visual-only", action="store_true")
    group.add_argument("--faults", action="store_true", help="Run the full audit plus four injected fault checks")
    parser.add_argument("--skip-faults", action="store_true", help="Explicitly omit the optional fault suite")
    args = parser.parse_args()
    if args.faults and args.skip_faults:
        parser.error("--faults and --skip-faults conflict")
    args.out.mkdir(parents=True, exist_ok=True)
    return Audit(args).run()


if __name__ == "__main__":
    sys.exit(main())
