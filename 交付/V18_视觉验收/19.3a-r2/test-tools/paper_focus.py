"""Measure pointer and first-Tab entry into paper mode on a production loopback."""
import json
import os
import sys
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright


def measure(browser, url, out):
    results = []
    active = """() => { const e = document.activeElement; return {
      tag: e.tagName, id: e.id, tabindex: e.getAttribute('tabindex'), text: e.textContent.slice(0, 12)
    } }"""
    for width, height in [(1440, 900), (390, 844), (360, 780)]:
        for path in ['click', 'firstTab']:
            page = browser.new_page(viewport=dict(width=width, height=height))
            grade = 'light' if path == 'click' else 'read'
            page.goto(f'{url.rstrip("/")}/?v18=1&debug=1&grade={grade}#/study')
            if path == 'click':
                page.wait_for_function("window.__v18Debug?.realmHost().state === 'LIVE_IDLE'")
                radio = page.get_by_role('radio', name='纸本')
                radio.wait_for()
                before = page.evaluate(active)
                radio.click()
            else:
                page.locator('#realm-reader-title').wait_for()
                before = page.evaluate(active)
                page.keyboard.press('Tab')
            page.locator('#realm-reader-title').wait_for()
            page.wait_for_timeout(500)
            after = page.evaluate(active)
            state = page.evaluate('__v18Debug.realmHost().state')
            passed = (after['tag'], after['id'], after['tabindex'], state) == (
                'H2', 'realm-reader-title', '-1', 'READ_ONLY')
            passed = passed and (path != 'firstTab' or before['tag'] == 'BODY')
            results.append(dict(width=width, height=height, path=path, before=before,
                                activeElement=after, state=state, passed=passed))
            out.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding='utf8')
            page.context.close()
            if not passed:
                raise AssertionError(results[-1])


if __name__ == '__main__':
    url, output = sys.argv[1:]
    if urlsplit(url).hostname != '127.0.0.1':
        raise ValueError('Expected a loopback preview')
    temp = (Path(__file__).resolve().parents[3] / 'website-cache' / 'tmp').resolve()
    if temp.drive.upper() != 'D:':
        raise ValueError(f'Expected a D drive temp root, got {temp}')
    temp.mkdir(parents=True, exist_ok=True)
    os.environ.update(dict.fromkeys(('TMP', 'TEMP', 'TMPDIR'), str(temp)))
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel='msedge', env=dict(os.environ),
                                             args=['--disable-breakpad', '--disable-crash-reporter'])
        measure(browser, url, Path(output))
        browser.close()
