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

def test_page_loads():
    with page_at(1440) as (page, errors):
        broken = page.evaluate("[...document.images].filter(i => i.complete && i.naturalWidth === 0 && i.loading !== 'lazy').map(i => i.src)")
        assert not errors, errors
        assert not broken, broken


SECTION_IDS = ['top', 'statement', 'highlights', 'work', 'expertise', 'about', 'archive', 'contact']


def test_shell():
    with page_at(1440) as (page, errors):
        assert page.evaluate("document.documentElement.lang") == 'ko'
        assert page.evaluate("document.documentElement.dataset.type") == 'software'
        assert page.locator('meta[name="site-kind"][content="gaming"]').count() == 1
        assert page.locator('meta[name="page-type"][content="software"]').count() == 1
        ids = page.evaluate("[...document.querySelectorAll('section[id], footer[id]')].map(e => e.id)")
        assert [i for i in ids if i in SECTION_IDS] == SECTION_IDS, ids
        for href in ('#work', '#about', '#contact'):
            assert page.locator(f'header.nav a[href="{href}"]').count() >= 1, href
        assert no_sideways_scroll(page)
    with page_at(320, 700) as (page, errors):
        assert no_sideways_scroll(page)


def test_hero():
    for w, h in ((1440, 900), (390, 844)):
        with page_at(w, h) as (page, errors):
            hero_h = page.evaluate("document.getElementById('top').getBoundingClientRect().height")
            next_top = page.evaluate("document.getElementById('statement').getBoundingClientRect().top")
            assert hero_h >= h - 1, (w, hero_h)
            assert next_top >= h - 1, (w, next_top)
            h1 = page.locator('#top h1').inner_text()
            assert '이학주' in h1 and '게임 개발자' in h1, h1
            btns = page.locator('#top a.btn')
            assert btns.count() == 2
            assert [btns.nth(i).inner_text().strip() for i in range(2)] == ['작품 보기', '연락하기']
            assert [btns.nth(i).get_attribute('href') for i in range(2)] == ['#work', '#contact']
            stage_imgs = page.locator('#top .hero__stage img')
            assert stage_imgs.count() >= 1
            stage_text = page.evaluate("document.querySelector('#top .hero__stage').innerText.trim()")
            assert stage_text == '', stage_text


ACCENT = 'rgb(147, 241, 247)'
INK = 'rgb(255, 255, 255)'


def test_statement():
    with page_at(1440) as (page, errors):
        sec = page.locator('#statement')
        assert sec.get_attribute('data-moment') == 'word-highlight'
        assert page.locator('#statement h2').count() == 1
        text = page.locator('#statement .mo-wh__text').inner_text()
        n_words = len(text.split())
        assert 12 <= n_words <= 40, n_words
        assert page.locator('#statement .mo-wh__text strong').inner_text().strip() == '끝까지'
        # scroll so the statement crosses the middle of the screen, then the accent word is lit
        page.evaluate("document.getElementById('statement').scrollIntoView({block: 'start'})")
        page.mouse.wheel(0, 300)
        page.wait_for_timeout(1200)
        colour = page.evaluate("getComputedStyle(document.querySelector('#statement .mo-wh__text strong').querySelector('span') || document.querySelector('#statement .mo-wh__text strong')).color")
        assert colour == ACCENT, colour


def test_highlights():
    with page_at(1440, 900) as (page, errors):
        sec = page.locator('#highlights')
        assert sec.get_attribute('data-moment') == 'pinned-chapters'
        assert '--h: 2' in (sec.get_attribute('style') or '')
        steps = page.locator('#highlights .mo-pc__step')
        assert steps.count() == 3
        assert [steps.nth(i).locator('.hl-big').inner_text().strip() for i in range(3)] == ['최우수상', '3', '우수상']
        assert [steps.nth(i).locator('h3').inner_text().strip() for i in range(3)] == ['만든다', '출시한다', '검증한다']
        assert steps.nth(0).locator('.hl-big').evaluate('e => getComputedStyle(e).color') == ACCENT
        # moment.js moves each step's figure into the shared .mo-pc__visuals frame
        assert page.locator('#highlights img').count() == 3
        # the stage holds still while the section scrolls
        top = page.evaluate("document.getElementById('highlights').offsetTop")
        tops = []
        for dy in (100, 400, 700):
            page.evaluate(f'window.scrollTo(0, {top} + {dy})')
            page.wait_for_timeout(500)
            tops.append(page.evaluate("document.querySelector('#highlights .mo-pc__grid').getBoundingClientRect().top"))
        assert max(tops) - min(tops) <= 2, tops
        assert not errors, errors
    with page_at(390, 844) as (page, errors):
        for i in range(3):
            el = page.locator('#highlights .mo-pc__step').nth(i)
            el.scroll_into_view_if_needed()
            assert el.is_visible()
            assert float(el.evaluate('e => getComputedStyle(e).opacity')) == 1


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
    return page.locator('#work .work-row:not([hidden])').count()


def test_work_table():
    with page_at(1440) as (page, errors):
        rows = page.locator('#work .work-row')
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
        row2 = page.locator('#work .work-row').nth(1)
        row2.scroll_into_view_if_needed()
        box = row2.bounding_box()
        page.mouse.click(box['x'] + box['width'] * 0.15, box['y'] + box['height'] / 2)
        assert page.locator('dialog.project-dialog[open] #case-title').inner_text().strip() == '20 SECONDS AGO'
        page.keyboard.press('Escape')
        assert page.locator('dialog.project-dialog[open]').count() == 0
        assert page.evaluate("document.activeElement.dataset.case") == 'case-20s'
        row3 = page.locator('#work .work-row').nth(2)
        box = row3.bounding_box()
        page.mouse.click(box['x'] + box['width'] * 0.5, box['y'] + box['height'] / 2)
        assert page.locator('dialog.project-dialog[open] #case-title').inner_text().strip() == 'TimeFork'
        page.locator('dialog.project-dialog .dialog-close').click()
        assert page.evaluate("document.activeElement.dataset.case") == 'case-timefork'


def test_filter_hides_from_tab():
    with page_at(1440) as (page, errors):
        page.locator('#work .filter[data-filter="unreal"]').click()
        seen = set()
        for _ in range(60):
            page.keyboard.press('Tab')
            c = page.evaluate("document.activeElement.closest('#work') ? (document.activeElement.dataset.case || '') : ''")
            if c:
                seen.add(c)
        assert seen == {'case-dna'}, seen


def test_work_rows_fit_phone():
    for w in (390, 320):
        with page_at(w, 844) as (page, errors):
            rows = page.locator('#work .work-row')
            for i in range(rows.count()):
                # no cell runs past its row (the row's ground may reach past it on purpose)
                assert rows.nth(i).evaluate('e => { const r = e.getBoundingClientRect(); return [...e.children].every(c => getComputedStyle(c).display === "none" || (c.getBoundingClientRect().right <= r.right + 1 && c.scrollWidth <= c.clientWidth + 1)); }'), (w, i)
            for cls in ('m-role', 'm-engine'):
                assert rows.nth(0).locator(f'.{cls}').evaluate('e => getComputedStyle(e).display') == 'none', (w, cls)
            assert no_sideways_scroll(page)


def test_rest_sections():
    with page_at(1440, 900) as (page, errors):
        cards = page.locator('#expertise .card')
        assert cards.count() == 3
        assert 'TimeFork' in cards.nth(1).inner_text()
        assert page.locator('#about img[src$="profile.jpg"]').count() == 1
        assert page.locator('#about .timeline-row').count() == 4
        for sid in ('expertise', 'about', 'archive'):
            h = page.evaluate(f"document.getElementById('{sid}').getBoundingClientRect().height")
            assert any(abs(h - n) <= n * 0.1 for n in (900, 1800)), (sid, h)
        rows = page.locator('#archive .work-row')
        assert rows.count() == 4
        titles = ['도플갱어 마을 탈출', 'MAYHEM', 'Under-Shield', '순천향대학교 G-LAMP 사업단 LAMP 서포터즈']
        for i, title in enumerate(titles):
            rows.nth(i).scroll_into_view_if_needed()
            box = rows.nth(i).bounding_box()
            page.mouse.click(box['x'] + box['width'] * 0.3, box['y'] + box['height'] / 2)
            assert page.locator('dialog.project-dialog[open] #case-title').inner_text().strip() == title
            assert page.locator('dialog.project-dialog[open] .work-links a').count() >= 1
            page.keyboard.press('Escape')
        assert not errors, errors


def _assert_everything_at_rest(page):
    colours = page.evaluate("[...document.querySelectorAll('#statement .mo-wh__text span, #statement .mo-wh__text strong')].map(e => getComputedStyle(e).color)")
    assert colours and all(c in (INK, ACCENT) for c in colours), set(colours)
    steps = page.locator('#highlights .mo-pc__step')
    for i in range(steps.count()):
        for el in (steps.nth(i), steps.nth(i).locator('p').first):
            assert float(el.evaluate('e => getComputedStyle(e).opacity')) == 1, i
    for sel in ('#top h1', '#top .hero__lead', '#top .hero__stage img'):
        assert float(page.locator(sel).evaluate('e => getComputedStyle(e).opacity')) == 1, sel


def test_motion_off_shows_everything():
    with page_at(1440, 900, reduced=True) as (page, errors):
        page.wait_for_timeout(800)
        _assert_everything_at_rest(page)
    with page_at(1440, 900) as (page, errors):
        btn = page.locator('.motion-button')
        assert btn.get_attribute('aria-pressed') == 'false'
        btn.click()
        page.wait_for_load_state('networkidle')
        page.wait_for_timeout(1200)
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
        for sel in ('main h1, main h2, footer h2', '#work .work-name', '#statement .mo-wh__text', '#highlights .mo-pc__step'):
            loc = page.locator(sel)
            assert loc.count() > 0, sel
            for i in range(loc.count()):
                st = loc.nth(i).evaluate('e => [getComputedStyle(e).opacity, getComputedStyle(e).visibility]')
                assert st == ['1', 'visible'], (sel, i, st)


MAIL = 'contact@hakjulee.com'


def test_contact_copies_email():
    with page_at(1440, 900, clipboard=True) as (page, errors):
        assert '메일 보내기' not in page.locator('#contact').inner_text()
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
            page.locator('#work .work-row').nth(1).locator('.work-open').evaluate('b => b.click()')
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


def test_row_focus_ring_phone():
    with page_at(390, 844) as (page, errors):
        page.locator('#work .filter[data-filter="research"]').focus()
        for _ in range(6):
            page.keyboard.press('Tab')
            if page.evaluate("!!document.activeElement.dataset.case"):
                break
        assert page.evaluate("!!document.activeElement.dataset.case")
        ring = page.evaluate("getComputedStyle(document.activeElement.closest('.work-row')).outlineStyle")
        assert ring == 'solid', ring


def test_cards_fit_320():
    with page_at(320, 700) as (page, errors):
        cards = page.locator('#expertise .card')
        for i in range(cards.count()):
            ok = cards.nth(i).evaluate('c => { const r = c.getBoundingClientRect(); return [...c.querySelectorAll("*")].every(e => e.getBoundingClientRect().right <= r.right + 1); }')
            assert ok, i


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
