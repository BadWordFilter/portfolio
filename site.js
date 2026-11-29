// hakjulee.com — page behaviour the kit does not provide: work filters, the project dialog, the motion switch.

export function initFilters(root) {
  const filters = [...root.querySelectorAll('#work .filter')];
  const rows = [...root.querySelectorAll('#work .work-row')];
  const count = root.querySelector('#work .filter-count');
  filters.forEach(button => button.addEventListener('click', () => {
    const filter = button.dataset.filter;
    filters.forEach(item => item.setAttribute('aria-pressed', String(item === button)));
    let shown = 0;
    rows.forEach(row => {
      row.hidden = filter !== 'all' && !row.dataset.tech.split(' ').includes(filter);
      if (!row.hidden) shown++;
    });
    count.textContent = `${shown} projects`;
  }));
}

export function initDialog(root) {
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
    root.documentElement.classList.add('dialog-open');
  }));
  root.querySelector('.dialog-close')?.addEventListener('click', () => dialog.close());
  dialog.addEventListener('click', event => {
    if (event.target !== dialog) return;
    const r = dialog.getBoundingClientRect();
    if (event.clientX < r.left || event.clientX > r.right || event.clientY < r.top || event.clientY > r.bottom) dialog.close();
  });
  dialog.addEventListener('close', () => {
    root.documentElement.classList.remove('dialog-open');
    opener?.focus();
  });
}

export function initMotionToggle(root) {
  const off = root.documentElement.dataset.motion === 'off';
  root.querySelectorAll('.motion-button').forEach(button => {
    button.setAttribute('aria-pressed', String(off));
    button.textContent = off ? '모션 켜기' : '모션 끄기';
    button.addEventListener('click', () => {
      try { off ? localStorage.removeItem('motionOff') : localStorage.setItem('motionOff', '1'); } catch (e) { return; }
      location.reload();   // the kit mounts its moments once, at load
    });
  });
}

export function initCopyMail(root) {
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

initFilters(document);
initDialog(document);
initMotionToggle(document);
initCopyMail(document);
