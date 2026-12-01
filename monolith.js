// hakjulee.com — Monolith: work filters, project dialog, copy-to-clipboard, motion switch,
// and the two quiet motions (statement read into ink, pictures revealed) when data-motion="on".

const root = document;
const html = root.documentElement;
const motionOn = () => html.dataset.motion === 'on';

function initFilters() {
  const filters = [...root.querySelectorAll('#work .filter')];
  const entries = [...root.querySelectorAll('#work .entry')];
  const count = root.querySelector('#work .filter-count');
  filters.forEach(button => button.addEventListener('click', () => {
    const filter = button.dataset.filter;
    filters.forEach(f => f.setAttribute('aria-pressed', String(f === button)));
    let shown = 0;
    entries.forEach(e => {
      e.hidden = filter !== 'all' && !e.dataset.tech.split(' ').includes(filter);
      if (!e.hidden) shown++;
    });
    count.textContent = `${shown} projects`;
  }));
}

function initDialog() {
  const dialog = root.querySelector('.project-dialog');
  const content = root.querySelector('.dialog-content');
  if (!dialog || !content) return;
  let opener = null;
  root.querySelectorAll('[data-case]').forEach(button => button.addEventListener('click', () => {
    const template = root.getElementById(button.dataset.case);
    if (!template) return;
    content.replaceChildren(template.content.cloneNode(true));
    opener = button;
    dialog.showModal();
    dialog.scrollTop = 0;
    html.classList.add('dialog-open');
  }));
  root.querySelector('.dialog-close')?.addEventListener('click', () => dialog.close());
  dialog.addEventListener('click', event => {
    if (event.target !== dialog) return;
    const r = dialog.getBoundingClientRect();
    if (event.clientX < r.left || event.clientX > r.right || event.clientY < r.top || event.clientY > r.bottom) dialog.close();
  });
  dialog.addEventListener('close', () => { html.classList.remove('dialog-open'); opener?.focus(); });
}

function initCopyMail() {
  root.querySelectorAll('.copy-mail').forEach(button => {
    const status = root.getElementById(button.getAttribute('aria-describedby'));
    const idle = status?.textContent;
    let timer;
    button.addEventListener('click', async () => {
      const text = button.dataset.copy;
      let ok = false;
      try { await navigator.clipboard.writeText(text); ok = true; } catch (e) {
        const area = Object.assign(root.createElement('textarea'), { value: text });   // older browsers, http
        area.setAttribute('readonly', ''); area.style.cssText = 'position:fixed;opacity:0';
        root.body.append(area); area.select();
        try { ok = root.execCommand('copy'); } catch (e2) { ok = false; }
        area.remove();
      }
      button.classList.toggle('is-copied', ok);
      if (status) status.textContent = ok ? '복사됨 · 메일 주소를 붙여 넣으세요' : `복사하지 못했어요 · ${text}`;
      clearTimeout(timer);
      timer = setTimeout(() => { button.classList.remove('is-copied'); if (status) status.textContent = idle; }, 2400);
    });
  });
}

function initMotionToggle() {
  const off = html.dataset.motion === 'off';
  root.querySelectorAll('.motion-button').forEach(button => {
    button.setAttribute('aria-pressed', String(off));
    button.textContent = off ? '모션 켜기' : '모션 끄기';
    button.addEventListener('click', () => {
      try { off ? localStorage.removeItem('motionOff') : localStorage.setItem('motionOff', '1'); }
      catch (e) { html.dataset.motion = 'off'; return; }
      location.reload();
    });
  });
}

// the statement is read into ink: a word lights once it rises past 62% of the screen
function initStatement() {
  const words = [...root.querySelectorAll('#statement .statement-text .w')];
  if (!words.length || !motionOn()) return;
  let ticking = false;
  const update = () => {
    ticking = false;
    const line = innerHeight * 0.62;
    words.forEach(w => w.classList.toggle('is-lit', w.getBoundingClientRect().top < line));
  };
  addEventListener('scroll', () => { if (!ticking) { ticking = true; requestAnimationFrame(update); } }, { passive: true });
  addEventListener('resize', update);
  update();
}

// pictures open from a slight crop as they enter
function initReveal() {
  const items = [...root.querySelectorAll('[data-reveal]')];
  if (!items.length || !motionOn()) return;
  if (!('IntersectionObserver' in window)) { items.forEach(i => i.classList.add('is-in')); return; }
  const io = new IntersectionObserver(list => list.forEach(e => {
    if (e.isIntersecting) { e.target.classList.add('is-in'); io.unobserve(e.target); }
  }), { rootMargin: '0px 0px -10% 0px' });
  items.forEach(i => io.observe(i));
}

function initNav() {
  const nav = root.querySelector('.nav');
  if (!nav) return;
  const update = () => nav.classList.toggle('is-solid', scrollY > 40);
  addEventListener('scroll', update, { passive: true });
  update();
}

initNav();
initFilters();
initDialog();
initCopyMail();
initMotionToggle();
initStatement();
initReveal();
