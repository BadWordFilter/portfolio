# hakjulee.com 리디자인 구현 계획

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 기존 콘텐츠를 그대로 쓰면서 hakjulee.com을 "차분한 다크 + 두 개의 스크롤 장면 + 표처럼 또렷한 작품 목록" 한 페이지로 다시 짓는다.

**Architecture:** 빌드 없는 정적 페이지. `index.html` 한 장에 8개 섹션, 디자인 토큰과 레이아웃·모션은 taste-skill 키트 파일을 `assets/`에 복사해 그대로 쓰고, 페이지 전용 스타일은 `site.css`, 필터·상세 창·모션 끄기는 `site.js`. 두 장면(`word-highlight`, `pinned-chapters`)은 키트의 `moments.js`가 `data-moment` 속성을 읽어 마운트한다.

**Tech Stack:** HTML/CSS/ES modules, taste-skill 키트(system.css/js, motion, layout, moments), Google Fonts(Sora, Figtree, Martian Mono), Pretendard Variable(jsdelivr), 검증은 Python Playwright 스크립트 + taste-skill 검사 스크립트.

**Spec:** `docs/superpowers/specs/2026-11-29-portfolio-redesign-design.md`

## Global Constraints

- 작업 브랜치 `redesign`. `main` 푸시 금지(주인이 미리보기 승인 후 별도 지시).
- 커밋에 넣는 것: `index.html`, `site.css`, `site.js`, `assets/`(키트 사본), `tests/`, `docs/superpowers/`, `.gitignore`. 작업 트리의 기존 미커밋 변경(`main.js`, `silk.js`, `style.css`, `concept.html`, PDF, `tmp/`, `.claude/`)은 절대 스테이징하지 않는다. `git add -A`/`git add .` 금지.
- `concept.css`, `concept.js`, `style.css`, `main.js`, `silk.js`는 지우지 않는다.
- `<html lang="ko" data-type="software" data-radius="soft" data-buttons="solid" data-motion>`, `<meta name="page-type" content="software">`, `<meta name="site-kind" content="gaming">`.
- 팔레트 `candy-on-black`, 서체 `sora`: `:root`는 `node C:/Users/probo/.claude/skills/taste-skill/scripts/start.mjs css --page gaming --palette candy-on-black --type sora --radius soft --history .taste-skill/history.json` 출력 그대로. 모든 font-family 스택 끝에 `'Pretendard Variable', Pretendard, sans-serif`.
- 포인트 컬러는 청록 하나. 바이올렛·라벤더 금지.
- Lenis·스크롤 가로채기 금지. 스크롤 연동은 `pinned-chapters`(+ `word-highlight`) 섹션 안에서만. 다른 섹션은 페이드인 없이 처음부터 보임.
- 이미지 아래 설명문(캡션) 금지. 무대 이미지 위에 글자·UI 금지.
- 섹션 큰 제목은 영어(Sora), 그 밖의 본문·버튼·프로젝트 정보는 한국어.
- 1440, 1024, 768, 390, 320에서 가로 스크롤 0.
- 로컬 서버: `python -m http.server 8765 --bind 127.0.0.1` (launch.json `portfolio-static`). Playwright는 `--use-angle=swiftshader --enable-unsafe-swiftshader`.

## Review Focus

1. **모션 끄기 + reduced motion:** 버튼을 누르거나 OS 설정이 켜져 있으면 두 장면이 멈추고 문장·단계가 전부 보여야 한다. 숨은 채로 남는 글자가 없어야 한다. → Task 7 `test_motion_off_shows_everything`
2. **좁은 화면(320·390)의 작품 목록:** 7개 칸이 넘치지 않고 이름·결과·연도만 남아야 한다. → Task 5 `test_work_rows_fit_phone`
3. **상세 창 연속 사용:** 줄 A를 열고 Esc, 줄 B를 열면 B의 내용이 나오고, 닫으면 포커스가 B 줄로 돌아와야 한다. → Task 5 `test_dialog_switch_and_focus`
4. **필터 후 상세 창:** Unreal 필터에서 보이는 줄만 열리고 숨은 줄은 키보드 탭 순서에서도 빠져야 한다. → Task 5 `test_filter_hides_from_tab`
5. **JS가 실패하거나 키트 모듈 로드가 늦을 때:** 스크립트 없이 열어도 모든 텍스트가 보여야 한다. → Task 7 `test_no_js_content_visible`

---

### Task 0: 브랜치, 키트 복사, 테스트 뼈대

**Files:**
- Create: `assets/` (키트 사본), `tests/site_check.py`, `tests/run.sh`
- Modify: `.gitignore` (`.superpowers/`, `.taste-skill/` 이미 추가됨, `tests/shots/` 추가)

**Interfaces:**
- Produces: `tests/site_check.py`의 `page_at(width: int, height: int=900, reduced: bool=False, js: bool=True) -> (browser, page)` 헬퍼와 `check(name, fn)` 러너. 각 테스트는 `def test_xxx(): ...`로 추가하고 `python -I tests/site_check.py [test_name]`로 실행. 실패 시 exit 1.

- [ ] **Step 1:** `git switch -c redesign`. 
- [ ] **Step 2:** 키트에서 아래만 `assets/`로 복사(데모·이미지 제외): `system.css`, `system.js`, `motion/motion.css`, `motion/motion.js`, `layout/layout.css`, `layout/layout.js`, `ui/cards.css`, `moments/moments.js`, `moments/lib.js`, `moments/word-highlight/moment.{css,js}`, `moments/pinned-chapters/moment.{css,js}`. 각 파일의 import 경로가 이 구조에서 해석되는지 `grep -n "import" assets/**/*.js`로 확인하고, 빠진 의존 파일이 있으면 같이 복사.
- [ ] **Step 3:** `tests/site_check.py` 작성: 서버 `http://127.0.0.1:8765/`, 헬퍼와 러너, 첫 테스트 `test_page_loads`(콘솔 에러 0, 4xx/5xx 응답 0, 모든 `<img>` naturalWidth>0).
- [ ] **Step 4:** 서버를 띄우고 `python -I tests/site_check.py test_page_loads` 실행. 기존 페이지에서 PASS 확인.
- [ ] **Step 5:** 커밋 `chore: copy taste-skill kit subset and add Playwright checks` (spec·plan 문서 포함).

### Task 1: 페이지 뼈대, 토큰, 내비·푸터

**Files:**
- Modify: `index.html` (head와 body 골격 교체, `<template id="case-*">` 8개와 `<dialog class="project-dialog">`는 그대로 유지)
- Create: `site.css`, `site.js`

**Interfaces:**
- Produces: 섹션 id `top`(hero), `statement`, `highlights`, `work`, `expertise`, `about`, `archive`, `contact`. 각 섹션 `main > section.section` + `.wrap` 하나, `style="--h: 1|2"`, `aria-labelledby`.
- Produces: `site.js` ES module, `export function initDialog(root: Document): void`, `export function initFilters(root: Document): void`, `export function initMotionToggle(root: Document): void` (Task 5·7에서 구현).

- [ ] **Step 1: 실패하는 테스트** `test_shell`: `html[lang=ko][data-type=software]`, `meta[name=site-kind][content=gaming]`, 8개 섹션 id가 순서대로 존재, 내비 링크 `#work`·`#about`·`#contact`, 1440·320에서 `document.documentElement.scrollWidth <= innerWidth`.
- [ ] **Step 2:** 실행해 FAIL 확인.
- [ ] **Step 3:** head 작성: 기존 title/description/og/canonical/icon 유지, `theme-color #000000`, 폰트 링크(Sora 400..500, Figtree 400..600, Martian Mono 400, Pretendard), `assets/system.css`·`motion.css`·`layout.css`·`ui/cards.css`·두 moment.css·`site.css`, starter의 `m-enter`·`mo-js` 인라인 두 줄, moments modulepreload. `site.css` 맨 위에 start.mjs css 출력 `:root` 붙여넣기 + 한글 폰트 스택 덮어쓰기. 내비는 키트 `nav-centre`(배정 목록 gaming 기본값 중 하나), 푸터 `footer-dark`: 기존 GitHub·Steam 링크, 저작권, 모션 끄기 버튼, 맨 위로.
- [ ] **Step 4:** `test_shell` PASS, `test_page_loads` PASS.
- [ ] **Step 5:** 커밋 `feat: new page shell with candy-on-black tokens`.

### Task 2: 첫 화면 (hero-product 변형)

**Files:** Modify `index.html` (`section#top`), `site.css`

- [ ] **Step 1: 테스트** `test_hero`: 1440x900과 390x844 모두 `#top`의 높이 ≥ 뷰포트 높이이고 `#statement`의 top ≥ 뷰포트 높이(다음 섹션이 안 보임). `h1` 텍스트에 "이학주"와 "게임 개발자". `#top a.btn` 2개, 텍스트 "작품 보기"(href `#work`), "연락하기"(href `#contact`). 무대 이미지 1장 이상, 무대 안에 텍스트 노드 0.
- [ ] **Step 2:** FAIL 확인.
- [ ] **Step 3:** `assets/layout/hero-product.html`(키트 원본)의 `<section class="hero …" data-enter>` 구조만 가져와 채운다. 고정 문구:
  - 위 라벨(Martian Mono): `HAKJU LEE`
  - h1: `이학주, 게임 개발자`
  - 리드: `Steam·STOVE에 게임 3개를 출시했고, 2026년 게임개발 경진대회에서 최우수상을 받았습니다.`
  - 무대: 화면 폭 사진형(정사각 모서리), `img/projects/twenty-seconds-loop.webp`를 주 이미지로. 여러 장 나열 여부는 빌더 판단(spec §9), 단 무대 위 글자 금지.
- [ ] **Step 4:** PASS.
- [ ] **Step 5:** 커밋 `feat: hero with name, release fact and key art stage`.

### Task 3: 한 문장 (word-highlight)

**Files:** Modify `index.html` (`section#statement`), `site.css`

- [ ] **Step 1: 테스트** `test_statement`: `#statement [data-moment="word-highlight"]` 존재, 문장 단어 수 12~40, 섹션 h2 존재(시각적으로 숨김 허용 `.sr-only`), 스크롤해서 섹션 중앙을 지나면 accent 단어의 color가 `rgb(147, 241, 247)`.
- [ ] **Step 2:** FAIL.
- [ ] **Step 3:** 마크업은 `C:/Users/probo/.claude/skills/taste-skill/assets/moments/word-highlight/demo.html`의 섹션 구조를 그대로 쓰고 글만 바꾼다. h2: `About the work`. 문장(고정): `아이디어를 플레이할 수 있는 게임으로 만들고, 스토어에 출시하고, 플레이어의 반응을 보며 끝까지 다듬습니다. 기획부터 프로그래밍, UI/UX, 출시 후 업데이트까지 직접 합니다.` 강조 단어: `끝까지`.
- [ ] **Step 4:** PASS (`--h: 1`).
- [ ] **Step 5:** 커밋 `feat: statement section with word-highlight moment`.

### Task 4: 하이라이트 (pinned-chapters)

**Files:** Modify `index.html` (`section#highlights`), `site.css`

- [ ] **Step 1: 테스트** `test_highlights`: `#highlights[data-moment="pinned-chapters"]`, `style` 안 `--h: 2`, 단계 3개, 각 단계에 큰 숫자/단어 요소와 그림 1장, 1440에서 섹션을 스크롤하는 동안 sticky 요소의 `getBoundingClientRect().top`이 일정(±2px), 390에서 세 단계 모두 보임.
- [ ] **Step 2:** FAIL.
- [ ] **Step 3:** `assets/moments/_demo/in-page-service.html`의 `section#ride` 구조를 그대로 쓰고 내용만 교체. h2: `Made, shipped, proven.` 단계(고정):
  1. 큰 글자 `최우수상` · 제목 `만든다` · 본문 `20 SECONDS AGO — 2026 SCHU AI·SW Festival 게임개발 경진대회` · 그림 `img/projects/twenty-seconds-loop.webp`
  2. 큰 글자 `3` · 제목 `출시한다` · 본문 `Hack.ing, PROJECT : GENESIS, No Place Like Home — Steam·STOVE` · 그림 `img/projects/nplh-steam.webp`
  3. 큰 글자 `우수상` · 제목 `검증한다` · 본문 `TimeFork — 2026 SCHU AI·SW Festival AI·SW프로젝트 경진대회` · 그림 `img/projects/timefork-dashboard.webp`
  큰 글자는 이 페이지에서 가장 큰 타이포(Sora 500, `clamp(96px, 14vw, 220px)` 범위, 빌더가 토큰에 맞춰 조정), 색은 accent.
- [ ] **Step 4:** PASS.
- [ ] **Step 5:** 커밋 `feat: highlights with pinned-chapters moment`.

### Task 5: 작품 목록, 필터, 상세 창

**Files:** Modify `index.html` (`section#work`), `site.css`, `site.js`

**Interfaces:**
- Consumes: 기존 `<template id="case-dna|case-20s|case-timefork|case-nplh|case-hacking|case-genesis|case-crc|case-fsm">`, `<dialog class="project-dialog">`.
- Produces: 각 줄 `<article class="work-row" data-tech="unity|unreal|research …">` 안에 `<button class="work-open" data-case="case-*">`(줄 전체를 덮는 `::after`, 지금 카드 방식과 동일). `initFilters` / `initDialog` 구현.

- [ ] **Step 1: 테스트**
  - `test_work_table`: 줄 8개, 순서와 값(고정 데이터, 아래 표)이 각 줄 텍스트에 포함, "8 projects" 표시.
  - `test_filters`: Unity → 6줄 "6 projects", Unreal → 1줄, Research → 2줄, 전체 → 8줄.
  - `test_dialog_switch_and_focus`: 2번 줄 이미지 영역 클릭 → `#case-title`이 "20 SECONDS AGO", Esc → 포커스가 그 줄 버튼, 3번 줄 클릭 → "TimeFork", 닫기 버튼 → 포커스 3번 줄.
  - `test_filter_hides_from_tab`: Unreal 필터 후 Tab을 반복해도 숨은 줄 버튼에 포커스 안 감.
  - `test_work_rows_fit_phone`: 390·320에서 각 줄 scrollWidth ≤ clientWidth, 역할·엔진 칸 `display:none`.
- [ ] **Step 2:** FAIL.
- [ ] **Step 3:** 줄 데이터(고정):

  | # | 이름 | data-tech | 역할 | 엔진 | 연도 | 결과 | case |
  |---|---|---|---|---|---|---|---|
  | 01 | 사용금지 | unreal | 팀장 · 프로그래밍 | Unreal Engine 5.7 · C++ | 2026 | 개발 중 | case-dna |
  | 02 | 20 SECONDS AGO | unity | 팀장 · 기획 · 프로그래밍 | Unity 6 · C# | 2026 | 최우수상 | case-20s |
  | 03 | TimeFork | unity research | 기획 · 개발 | Python · Unity | 2026 | 우수상 | case-timefork |
  | 04 | No Place Like Home | unity | 프로그래밍 · UI/UX 디자인 | Unity · C# | 2026 | Steam 출시 | case-nplh |
  | 05 | Hack.ing | unity | 프로그래밍 · UI/UX 디자인 | Unity · C# | 2024 | STOVE 판매 8위 | case-hacking |
  | 06 | PROJECT : GENESIS | unity | 프로그래밍 · UI/UX 디자인 | Unity · C# | 2023–24 | Steam · STOVE 출시 | case-genesis |
  | 07 | VR Interaction | unity | 인턴 · VR 인터랙션 | Unity · C# | 2026 | 개발 중 | case-crc |
  | 08 | FSM & NPC Performance | research | 연구 | Unity · C# | 2025 | DCS 동상 | case-fsm |

  한 줄 설명은 지금 카드의 `.project-desc` 문장을 그대로. h2 `Built to be played.` 유지. 호버 시 줄 배경이 surface로 밝아지고 썸네일(`img/projects/*`, 없으면 줄 안 썸네일 생략)이 줄 오른쪽 칸 안에 나타남.
  `initDialog`/`initFilters`는 지금 `concept.js`의 로직을 옮긴다(dialog showModal, 바깥 클릭 닫기, close 시 opener 포커스, 필터는 `hidden` 속성 + 카운트 문구 `${n} projects`).
- [ ] **Step 4:** 다섯 테스트 PASS.
- [ ] **Step 5:** 커밋 `feat: work index table with filters and detail dialog`.

### Task 6: 역량, 소개, 더 보기, 연락

**Files:** Modify `index.html` (`#expertise`, `#about`, `#archive`, `#contact`), `site.css`

- [ ] **Step 1: 테스트** `test_rest_sections`: 역량 카드 3개(현재 문구 그대로, ANALYSIS 카드에 "TimeFork" 포함), `#about img[src$="profile.jpg"]`, 타임라인 4줄, `#archive details` 4개 각각 열림, `#contact a[href="mailto:contact@hakjulee.com"]`, 1440x900에서 각 섹션 높이가 900 또는 1800 ±10%.
- [ ] **Step 2:** FAIL.
- [ ] **Step 3:** 지금 `index.html`의 해당 섹션 문구와 링크를 그대로 옮기고 키트 카드 한 종류(`cards.css`)와 `.wrap` 그리드로 배치. h2는 지금 영어 제목 유지(`Craft, backed by practice.`, `Beyond the highlights.`, `Let's make it playable.`), 소개 h2는 지금 한국어 문장 유지. 마감은 배정 목록의 `close-word`.
- [ ] **Step 4:** PASS.
- [ ] **Step 5:** 커밋 `feat: expertise, about, archive and contact sections`.

### Task 7: 모션 끄기와 안전장치

**Files:** Modify `site.js`, `site.css`

**Interfaces:** `initMotionToggle`: 버튼 `.motion-button` 클릭 시 `<html data-motion="off">` 토글, `localStorage('motionOff')` 저장(try/catch), `aria-pressed` 갱신, 문구 "모션 끄기"/"모션 켜기". 키트가 `data-motion`의 다른 값을 쓰면 그 값을 따른다(`assets/motion/motion.js`에서 확인).

- [ ] **Step 1: 테스트**
  - `test_motion_off_shows_everything`: (a) `reduced_motion='reduce'`로 열었을 때, (b) 모션 끄기 버튼을 눌렀을 때 각각 `#statement` 모든 단어 color = ink, `#highlights` 세 단계 모두 화면에 보이는 위치(opacity 1), `#top`의 등장 요소 opacity 1.
  - `test_no_js_content_visible`: JS 끈 채로 열어 8개 섹션의 모든 h2·작품 줄 텍스트가 opacity 1, visibility visible.
- [ ] **Step 2:** FAIL.
- [ ] **Step 3:** 구현. 새로고침해도 모션 끄기 상태 유지.
- [ ] **Step 4:** PASS.
- [ ] **Step 5:** 커밋 `feat: motion toggle and no-js fallbacks`.

### Task 8: taste-skill 검사 통과

**Files:** 지적된 파일 수정, 필요 시 `.taste-skill/waivers.json`

- [ ] **Step 1:** `node C:/Users/probo/.claude/skills/taste-skill/scripts/gate.mjs --start index.html --kind gaming --category "game developer portfolio" --primary "작품 보기"` (기존 빌드의 페이지를 새 페이지로 갱신).
- [ ] **Step 2:** `copy-lint.mjs index.html --kind gaming`, `consistency.mjs ... --page gaming`, `assets/layout/check.mjs ... --sizes 1440x900,1024x768,820x1180,768x1024,390x844`, `perf.mjs` 실행 (명령은 taste-skill SKILL.md §4 단계 6 그대로, `--profile .taste-skill/chrome-check`).
- [ ] **Step 3:** FAIL을 고친다. 이 페이지에 맞지 않는 판정(예: 개인 포트폴리오라 "구매자" 문구 요구)은 waiver에 이유와 함께 최대 5개.
- [ ] **Step 4:** `gate.mjs index.html` → `GATE: PASS` 또는 `GATE: OPEN`(3라운드 이내). `python -I tests/site_check.py` 전체 PASS.
- [ ] **Step 5:** 커밋 `fix: pass taste-skill checks`.

### Task 9: 미리보기 전달 (배포 안 함)

- [ ] **Step 1:** Playwright로 1440·1024·768·390·320 전체 페이지 스크린샷과 하이라이트 스크롤 3단계 캡처를 `tests/shots/`에 저장.
- [ ] **Step 2:** `git push -u origin redesign` (main 아님, Pages는 main만 배포).
- [ ] **Step 3:** 주인에게 스크린샷 전달 + 로컬 미리보기 주소 + 확인 항목(팔레트, 첫 화면 무대 이미지) 보고. `main` 병합·배포는 주인 승인 후 별도.
