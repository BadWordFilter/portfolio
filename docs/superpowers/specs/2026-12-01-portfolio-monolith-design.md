# hakjulee.com — "Monolith" 디자인 문서

작성 2026-12-01 · 브랜치 `redesign-monolith` (`redesign`에서 분기) · 이전 문서 `2026-11-29-portfolio-redesign-design.md`를 대체

## 의도

주인이 지금까지의 디자인(Obsidian Atelier, Playful Precision, 11월 candy-on-black 리디자인)을 모두 버리고 **"차분하고 절제된 미니멀 프리미엄"과 "웅장하고 묵직한 럭셔리"의 융합**을 요청했다. 시안 A/B/C 중 **A. Monolith**를 골랐다(2026-12-01). 대상은 그대로 모두(게임사, 지스타·투자자, 소프트웨어 회사, 일반인, 협업자), 이학주 **개인** 포트폴리오.

- 미니멀: 색은 거의 없음, 얇은 선, 넓은 여백, 작은 대문자 라벨.
- 묵직함: 화면을 가로지르는 거대한 세리프 이름, 큰 세리프 제목, 큰 숫자.

## 반목표

- 금색·장식·광택(예전 Obsidian Atelier로 회귀).
- 형광 포인트, 카드가 잔뜩 늘어선 UI 키트 느낌.
- 섹션마다 튀는 애니메이션.

## 시스템

| 항목 | 값 |
|---|---|
| 바탕 | `#0c0b09` (따뜻한 검정), 서피스 `#14120f` |
| 글씨 | `#ece6da` (아이보리), 보조 `#8a8478`, 선 `#2a2722` |
| 강조 | 따로 없음. 결과·수상은 아이보리 + 세리프 이탤릭으로 구분 |
| 영문 제목 | Bodoni Moda 400–500 (이탤릭 포함) |
| 한글 제목 | Noto Serif KR 400–600 |
| 본문 | Pretendard Variable |
| 라벨 | Pretendard 11–12px, 대문자, 자간 .2em |
| 여백 | 좌우 `clamp(20px, 5vw, 72px)`, 섹션 간 18–22vh |

## 페이지 (id 유지)

1. `#top` 첫 화면: 위 내비(Hakju Lee / Work · About · Contact), 아래쪽에 라벨 + 리드 문단, 그 아래 화면 폭의 거대한 이름 **Hakju *Lee***. 이어서 화면 폭의 어둡게 처리한 게임 이미지 띠.
2. `#statement`: 소개 문장(한글 세리프, 큰 크기)이 스크롤에 따라 흐린 글씨에서 한 단어씩 밝아짐.
3. `#highlights` "Recognition": 세 칸 장부. 거대한 세리프 숫자·단어(최우수상 / 03 / 우수상)와 한 줄 설명.
4. `#work` "Selected work": 번호 · 제목(세리프) · 설명 · 역할/엔진/연도/결과 정의 목록 · 큰 이미지. 필터 유지. 항목을 누르면 상세 창.
5. `#expertise`: 로마 숫자 I–III, 세리프 제목, 3열.
6. `#about`: 채도를 낮춘 프로필 사진 + 소개 + 경력 장부.
7. `#archive`: 목록(세리프 제목, 한 줄 설명, 결과). 누르면 상세 창. 5개(캡스톤 포함).
8. `#contact`: 큰 세리프 "Let's make it playable." + 메일 주소 버튼(누르면 복사) + 푸터(GitHub, Steam, 모션 끄기, 맨 위로).

상세 창: 서피스 바탕, 세리프 제목, 이미지, 기존 템플릿 13개 내용 그대로.

## 움직임

첫 화면 등장(이름이 아래에서 천천히), `#statement` 단어 밝아짐, 이미지가 화면에 들어올 때 살짝 확대에서 원래 크기로. 그 외 없음. `prefers-reduced-motion`과 모션 끄기 버튼(localStorage `motionOff`)에서 모두 정지, 스크립트 없이도 모든 내용 보임.

## 구현

빌드 없는 정적 페이지. taste-skill 키트는 쓰지 않는다(`index.html`에서 `assets/` 로드 제거, 파일은 남김). 새 파일 `monolith.css`, `monolith.js`. 기존 `site.css`, `site.js`는 남겨 두되 로드하지 않음. 콘텐츠와 상세 창 템플릿은 현재 `index.html`에서 그대로 옮긴다. 검증은 `tests/site_check.py`를 새 구조에 맞게 갱신. 배포(main 병합)는 주인이 미리보기를 본 뒤.
