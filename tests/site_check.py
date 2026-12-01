"""Browser checks for hakjulee.com (Monolith design: docs/superpowers/specs/2026-12-01-portfolio-monolith-design.md).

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
def page_at(width, height=900, reduced=False, js=True, clipboard=False):
    """Open the site at a viewport; yields (page, errors) where errors collects console/page/HTTP errors."""
    ctx = _get_browser().new_context(
        viewport={'width': width, 'height': height},
        reduced_motion='reduce' if reduced else 'no-preference',
        java_script_enabled=js,
    )
    if clipboard:
        ctx.grant_permissions(['clipboard-read', 'clipboard-write'], origin=URL.rstrip('/'))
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

INK = 'rgb(236, 230, 218)'
DIM_MAX = 200   # a dimmed statement word: every channel well under the ink's


def test_page_loads():
    with page_at(1440) as (page, errors):
        broken = page.evaluate("[...document.images].filter(i => i.complete && i.naturalWidth === 0 && i.loading !== 'lazy').map(i => i.src)")
        assert not errors, errors
        assert not broken, broken


SECTION_IDS = ['top', 'statement', 'highlights', 'work', 'expertise', 'about', 'archive', 'contact']


def test_shell():
    with page_at(1440) as (page, errors):
        assert page.evaluate("document.documentElement.lang") == 'ko'
        ids = page.evaluate("[...document.querySelectorAll('section[id], footer[id]')].map(e => e.id)")
        assert [i for i in ids if i in SECTION_IDS] == SECTION_IDS, ids
        for href in ('#work', '#about', '#contact'):
            assert page.locator(f'header.nav a[href="{href}"]').count() >= 1, href
        assert page.evaluate("getComputedStyle(document.body).backgroundColor") == 'rgb(12, 11, 9)'
        assert no_sideways_scroll(page)


def test_hero():
    for w, h in ((1440, 900), (390, 844)):
        with page_at(w, h) as (page, errors):
            first = page.evaluate("document.querySelector('#top .hero-screen').getBoundingClientRect().height")
            assert abs(first - h) <= 1, (w, first)
            name = page.locator('#top h1')
            assert 'Hakju' in name.inner_text() and 'Lee' in name.inner_text()
            nb = name.bounding_box()
            assert nb['y'] + nb['height'] <= h + 1 and nb['x'] + nb['width'] <= w + 1, (w, nb)
            assert '게임 개발자' in page.locator('#top .hero-lead').inner_text()
            links = page.locator('#top .hero-links a')
            assert [links.nth(i).get_attribute('href') for i in range(links.count())] == ['#work', '#contact']
            assert page.locator('#top .hero-strip img').count() == 1
            assert no_sideways_scroll(page)


def _word_colours(page):
    return page.evaluate("[...document.querySelectorAll('#statement .statement-text .w')].map(e => getComputedStyle(e).color)")


def _dim(c):
    nums = [int(x) for x in c[c.index('(') + 1:c.index(')')].split(',')[:3]]
    return max(nums) < DIM_MAX


def test_statement():
    with page_at(1440) as (page, errors):
        words = page.locator('#statement .statement-text .w')
        assert 12 <= words.count() <= 40, words.count()
        page.wait_for_timeout(300)
        assert _dim(_word_colours(page)[-1])          # before it is read, the end of the line is dim
        page.evaluate("document.getElementById('statement').scrollIntoView({block: 'start'})")
        page.mouse.wheel(0, 200)
        page.wait_for_timeout(900)
        assert _word_colours(page)[0] == INK           # read words turn to ink


def test_highlights():
    with page_at(1440, 900) as (page, errors):
        items = page.locator('#highlights .ledger-item')
        assert items.count() == 3
        assert [items.nth(i).locator('.ledger-big').inner_text().strip() for i in range(3)] == ['최우수상', '03', '우수상']
        sizes = [items.nth(i).locator('.ledger-big').evaluate('e => parseFloat(getComputedStyle(e).fontSize)') for i in range(3)]
        assert min(sizes) >= 56, sizes


WORK_ROWS = [
    ('01', '사용금지', '팀장 · 프로그래밍', 'Unreal Engine 5.7 · C++', '2026', '개발 중'),
    ('02', '20 SECONDS AGO', '팀장 · 기획 · 프로그래밍', 'Unity 6 · C#', '2026', '최우수상'),
    ('03', 'TimeFork', '기획 · 개발', 'Python · Unity', '2026', '우수상'),
    ('04', 'No Place Like Home', '프로그래밍 · UI/UX 디자인', 'Unity · C#', '2026', 'Steam 출시'),
    ('05', 'Hack.ing', '프로그래밍 · UI/UX 디자인', 'Unity · C#', '2024', 'STOVE 판매 8위'),
    ('06', 'PROJECT : GENESIS', '프로그래밍 · UI/UX 디자인', 'Unity · C#', '2023–24', 'Steam · STOVE 출시'),
    ('07', 'VR Interaction', '인턴 · VR 인터랙션', 'Unity · C#', '2026', '개발 중'),
    ('08', 'FSM & NPC Performance', '연구', 'Unity · C#', '2025', 'DCS 동상'),
]


def visible_rows(page):
    return page.locator('#work .entry:not([hidden])').count()


def test_work_entries():
    with page_at(1440) as (page, errors):
        rows = page.locator('#work .entry')
        assert rows.count() == 8
        for i, cells in enumerate(WORK_ROWS):
            text = rows.nth(i).inner_text()
            for c in cells:
                assert c in text, (i, c, text)
        assert page.locator('#work .filter-count').inner_text().strip() == '8 projects'


def test_filters():
    with page_at(1440) as (page, errors):
        for f, n in (('unity', 6), ('unreal', 1), ('research', 2), ('all', 8)):
            page.locator(f'#work .filter[data-filter="{f}"]').click()
            assert visible_rows(page) == n, (f, visible_rows(page))
            assert page.locator('#work .filter-count').inner_text().strip() == f'{n} projects'
            assert page.locator(f'#work .filter[data-filter="{f}"]').get_attribute('aria-pressed') == 'true'


def test_dialog_switch_and_focus():
    with page_at(1440) as (page, errors):
        row2 = page.locator('#work .entry').nth(1)
        row2.scroll_into_view_if_needed()
        box = row2.bounding_box()
        page.mouse.click(box['x'] + box['width'] * 0.2, box['y'] + 40)
        assert page.locator('dialog.project-dialog[open] #case-title').inner_text().strip() == '20 SECONDS AGO'
        page.keyboard.press('Escape')
        assert page.locator('dialog.project-dialog[open]').count() == 0
        assert page.evaluate("document.activeElement.dataset.case") == 'case-20s'
        row3 = page.locator('#work .entry').nth(2)
        row3.scroll_into_view_if_needed()
        box = row3.bounding_box()
        page.mouse.click(box['x'] + box['width'] * 0.8, box['y'] + box['height'] / 2)
        assert page.locator('dialog.project-dialog[open] #case-title').inner_text().strip() == 'TimeFork'
        page.locator('dialog.project-dialog .dialog-close').click()
        assert page.evaluate("document.activeElement.dataset.case") == 'case-timefork'


def test_filter_hides_from_tab():
    with page_at(1440) as (page, errors):
        page.locator('#work .filter[data-filter="unreal"]').click()
        seen = set()
        for _ in range(40):
            page.keyboard.press('Tab')
            c = page.evaluate("document.activeElement.closest('#work') ? (document.activeElement.dataset.case || '') : ''")
            if c:
                seen.add(c)
        assert seen == {'case-dna'}, seen


def test_narrow_screens_fit():
    for w in (390, 320):
        with page_at(w, 844) as (page, errors):
            assert no_sideways_scroll(page)
            over = page.evaluate("[...document.querySelectorAll('main *, footer *')].filter(e => { const r = e.getBoundingClientRect(); return r.width && r.right > innerWidth + 1 && getComputedStyle(e).position !== 'fixed' && !e.closest('.hero-name'); }).slice(0, 5).map(e => e.tagName + '.' + e.className)")
            assert not over, (w, over)


def test_rest_sections():
    with page_at(1440, 900) as (page, errors):
        items = page.locator('#expertise .expertise-item')
        assert items.count() == 3
        assert 'TimeFork' in items.nth(1).inner_text()
        assert page.locator('#about img[src$="profile.jpg"]').count() == 1
        assert page.locator('#about .timeline-row').count() == 4
        rows = page.locator('#archive .archive-row')
        titles = ['도플갱어 마을 탈출', 'MAYHEM', 'Under-Shield', '순천향대학교 G-LAMP 사업단 LAMP 서포터즈', '제20회 캡스톤디자인 경진대회']
        assert rows.count() == len(titles)
        for i, title in enumerate(titles):
            rows.nth(i).scroll_into_view_if_needed()
            box = rows.nth(i).bounding_box()
            page.mouse.click(box['x'] + box['width'] * 0.3, box['y'] + box['height'] / 2)
            assert page.locator('dialog.project-dialog[open] #case-title').inner_text().strip() == title
            assert page.locator('dialog.project-dialog[open] .work-links a').count() >= 1
            page.keyboard.press('Escape')
        assert not errors, errors


def _assert_everything_at_rest(page):
    cols = _word_colours(page)
    assert cols and all(c == INK for c in cols), set(cols)
    for sel in ('#top h1', '#top .hero-lead', '#top .hero-strip img', '#work .entry img'):
        assert float(page.locator(sel).first.evaluate('e => getComputedStyle(e).opacity')) == 1, sel


def test_motion_off_shows_everything():
    with page_at(1440, 900, reduced=True) as (page, errors):
        page.wait_for_timeout(800)
        _assert_everything_at_rest(page)
    with page_at(1440, 900) as (page, errors):
        btn = page.locator('.motion-button')
        assert btn.get_attribute('aria-pressed') == 'false'
        btn.click()
        page.wait_for_load_state('networkidle')
        page.wait_for_timeout(1000)
        btn = page.locator('.motion-button')
        assert btn.get_attribute('aria-pressed') == 'true'
        assert btn.inner_text().strip() == '모션 켜기'
        assert page.evaluate("document.documentElement.dataset.motion") == 'off'
        _assert_everything_at_rest(page)
        btn.click()
        page.wait_for_load_state('networkidle')
        page.wait_for_timeout(600)
        assert page.locator('.motion-button').get_attribute('aria-pressed') == 'false'


def test_no_js_content_visible():
    with page_at(1440, 900, js=False) as (page, errors):
        for sel in ('main h1, main h2, footer h2', '#work .entry-title', '#statement .statement-text', '#work .entry img'):
            loc = page.locator(sel)
            assert loc.count() > 0, sel
            for i in range(loc.count()):
                st = loc.nth(i).evaluate('e => [getComputedStyle(e).opacity, getComputedStyle(e).visibility]')
                assert st == ['1', 'visible'], (sel, i, st)


MAIL = 'contact@hakjulee.com'


def test_contact_copies_email():
    with page_at(1440, 900, clipboard=True) as (page, errors):
        copy = page.locator('#contact .copy-mail')
        assert copy.count() == 1
        assert MAIL in copy.inner_text()
        copy.scroll_into_view_if_needed()
        copy.click()
        assert page.evaluate('navigator.clipboard.readText()') == MAIL
        assert '복사됨' in page.locator('#contact .copy-status').inner_text()
        assert not errors, errors
    with page_at(390, 844, clipboard=True) as (page, errors):
        copy = page.locator('#contact .copy-mail')
        copy.scroll_into_view_if_needed()
        assert copy.bounding_box()['height'] >= 44
        assert no_sideways_scroll(page)


def test_dialog_styled():
    for w, h in ((1440, 900), (390, 844)):
        with page_at(w, h) as (page, errors):
            page.locator('#work .entry').nth(1).locator('.entry-open').evaluate('b => b.click()')
            dlg = page.locator('dialog.project-dialog[open]')
            assert dlg.count() == 1
            bg = dlg.evaluate('d => getComputedStyle(d).backgroundColor')
            assert bg not in ('rgb(255, 255, 255)', 'rgba(0, 0, 0, 0)'), bg
            box = dlg.bounding_box()
            assert box['x'] >= 0 and box['x'] + box['width'] <= w and box['height'] <= h, (w, box)
            img = dlg.locator('img').first.bounding_box()
            assert img['x'] >= box['x'] and img['x'] + img['width'] <= box['x'] + box['width'] + 1, (w, img)
            close = dlg.locator('.dialog-close').bounding_box()
            assert close['width'] >= 44 and close['height'] >= 44, close
            assert page.evaluate("getComputedStyle(document.documentElement).overflow") == 'hidden'


def test_entry_focus_ring():
    for w in (1440, 390):
        with page_at(w, 844) as (page, errors):
            page.locator('#work .filter[data-filter="research"]').focus()
            for _ in range(6):
                page.keyboard.press('Tab')
                if page.evaluate("!!document.activeElement.dataset.case"):
                    break
            assert page.evaluate("!!document.activeElement.dataset.case")
            ring = page.evaluate("getComputedStyle(document.activeElement.closest('.entry')).outlineStyle")
            assert ring == 'solid', (w, ring)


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
