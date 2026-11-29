"""Browser checks for hakjulee.com.

Run with the static server up (launch.json "portfolio-static", port 8765):
    python -I tests/site_check.py            # every test
    python -I tests/site_check.py test_hero  # one test
Exit code 1 when any test fails.
"""
import sys
import traceback
from contextlib import contextmanager

from playwright.sync_api import sync_playwright

URL = 'http://127.0.0.1:8765/'
ARGS = ['--use-angle=swiftshader', '--enable-unsafe-swiftshader']

_pw = None
_browser = None


def _get_browser():
    global _pw, _browser
    if _browser is None:
        _pw = sync_playwright().start()
        _browser = _pw.chromium.launch(args=ARGS)
    return _browser


@contextmanager
def page_at(width, height=900, reduced=False, js=True):
    """Open the site at a viewport; yields (page, errors) where errors collects console/page/HTTP errors."""
    ctx = _get_browser().new_context(
        viewport={'width': width, 'height': height},
        reduced_motion='reduce' if reduced else 'no-preference',
        java_script_enabled=js,
    )
    page = ctx.new_page()
    errors = []
    page.on('console', lambda m: m.type == 'error' and errors.append(f'console: {m.text}'))
    page.on('pageerror', lambda e: errors.append(f'pageerror: {e}'))
    page.on('response', lambda r: r.status >= 400 and errors.append(f'http {r.status}: {r.url}'))
    page.goto(URL, wait_until='networkidle')
    page.wait_for_timeout(400)
    try:
        yield page, errors
    finally:
        ctx.close()


def no_sideways_scroll(page):
    return page.evaluate('document.documentElement.scrollWidth <= innerWidth')


# ---------------------------------------------------------------- tests

def test_page_loads():
    with page_at(1440) as (page, errors):
        broken = page.evaluate("[...document.images].filter(i => i.complete && i.naturalWidth === 0 && i.loading !== 'lazy').map(i => i.src)")
        assert not errors, errors
        assert not broken, broken


# ---------------------------------------------------------------- runner

def main(argv):
    names = argv[1:] or [n for n in globals() if n.startswith('test_')]
    failed = 0
    for name in names:
        try:
            globals()[name]()
            print(f'PASS {name}')
        except Exception:
            failed += 1
            print(f'FAIL {name}')
            traceback.print_exc(limit=1)
    if _browser:
        _browser.close()
        _pw.stop()
    print(f'{len(names) - failed}/{len(names)} passed')
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
