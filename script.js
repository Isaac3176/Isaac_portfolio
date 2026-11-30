(() => {
  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const root = document.documentElement;
  const EMAIL = 'isaactesfalidet6@gmail.com';

  /* ---------- cursor spotlight + per-card glow ---------- */
  const mouse = { x: -9999, y: -9999 };
  window.addEventListener('pointermove', (e) => {
    mouse.x = e.clientX; mouse.y = e.clientY;
    root.style.setProperty('--mx', e.clientX + 'px');
    root.style.setProperty('--my', e.clientY + 'px');
    requestField();
  }, { passive: true });
  document.addEventListener('pointerleave', () => { mouse.x = mouse.y = -9999; requestField(); });

  document.querySelectorAll('.card').forEach((card) => {
    card.addEventListener('pointermove', (e) => {
      const r = card.getBoundingClientRect();
      card.style.setProperty('--cx', (e.clientX - r.left) + 'px');
      card.style.setProperty('--cy', (e.clientY - r.top) + 'px');
    });
  });

  /* ---------- reactive dot field (canvas) ---------- */
  const canvas = document.getElementById('field');
  const ctx = canvas.getContext('2d');
  const GAP = 28, RADIUS = 170;
  let W = 0, H = 0, dpr = 1, queued = false;

  function resize() {
    dpr = Math.min(window.devicePixelRatio || 1, 2);
    W = window.innerWidth; H = window.innerHeight;
    canvas.width = W * dpr; canvas.height = H * dpr;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    drawField();
  }

  function drawField() {
    queued = false;
    ctx.clearRect(0, 0, W, H);
    const ox = (W % GAP) / 2, oy = (H % GAP) / 2;
    for (let x = ox; x < W; x += GAP) {
      for (let y = oy; y < H; y += GAP) {
        const dx = x - mouse.x, dy = y - mouse.y;
        const d = Math.sqrt(dx * dx + dy * dy);
        let px = x, py = y, a = 0.07, s = 1;
        if (d < RADIUS) {
          const t = 1 - d / RADIUS;            // 0..1, stronger near cursor
          const push = t * t * 10;              // dots bulge away from cursor
          px += (dx / (d || 1)) * push;
          py += (dy / (d || 1)) * push;
          a = 0.07 + t * 0.55;
          s = 1 + t * 1.1;
          ctx.fillStyle = `rgba(198,243,109,${a})`;
        } else {
          ctx.fillStyle = `rgba(255,255,255,${a})`;
        }
        ctx.fillRect(px - s / 2, py - s / 2, s, s);
      }
    }
  }

  function requestField() {
    if (!queued) { queued = true; requestAnimationFrame(drawField); }
  }

  window.addEventListener('resize', resize);
  resize();

  /* ---------- text scramble on the name ---------- */
  const scrambleEl = document.querySelector('[data-scramble]');
  const GLYPHS = '!<>-_\\/[]{}—=+*^?#01';
  function scramble(el) {
    const final = el.textContent;
    if (reduceMotion) return;
    let frame = 0;
    const queue = [...final].map((ch, i) => ({ ch, start: Math.floor(i * 0.8), end: Math.floor(i * 0.8) + 6 + Math.floor(Math.random() * 8) }));
    const tick = () => {
      let out = '', done = 0;
      for (const q of queue) {
        if (q.ch === ' ' || frame >= q.end) { out += q.ch; done++; }
        else if (frame >= q.start) out += `<span class="scr">${GLYPHS[Math.floor(Math.random() * GLYPHS.length)]}</span>`;
        else out += '&nbsp;';
      }
      el.innerHTML = out;
      if (done < queue.length) { frame++; requestAnimationFrame(tick); }
      else el.textContent = final;
    };
    tick();
  }
  if (scrambleEl) {
    scramble(scrambleEl);
    scrambleEl.addEventListener('mouseenter', () => scramble(scrambleEl));
  }

  /* ---------- reveal on scroll + active nav ---------- */
  const revealTargets = document.querySelectorAll('.block > *:not(.block-title), .card, .shot');
  if ('IntersectionObserver' in window && !reduceMotion) {
    revealTargets.forEach((el) => el.classList.add('reveal'));
    const io = new IntersectionObserver((entries) => {
      entries.forEach((e) => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
    revealTargets.forEach((el) => io.observe(el));
  }

  const navLinks = [...document.querySelectorAll('.toc a')];
  const sections = navLinks.map((a) => document.querySelector(a.getAttribute('href')));
  function updateActive() {
    const y = window.innerHeight * 0.35;
    let current = sections[0];
    for (const s of sections) if (s && s.getBoundingClientRect().top <= y) current = s;
    // bottom of page → last section
    if (window.innerHeight + window.scrollY >= document.body.scrollHeight - 4) current = sections[sections.length - 1];
    navLinks.forEach((a) => a.classList.toggle('active', a.getAttribute('href') === '#' + current.id));
  }
  window.addEventListener('scroll', updateActive, { passive: true });
  updateActive();

  /* ---------- animated counters ---------- */
  const counters = document.querySelectorAll('[data-count]');
  function runCounter(el) {
    const from = parseFloat(el.dataset.count), to = parseFloat(el.dataset.to), dec = +(el.dataset.dec || 0);
    if (reduceMotion) { el.textContent = to.toFixed(dec); return; }
    const t0 = performance.now(), dur = 1600;
    const step = (now) => {
      const p = Math.min((now - t0) / dur, 1);
      const eased = 1 - Math.pow(1 - p, 4);
      el.textContent = (from + (to - from) * eased).toFixed(dec);
      if (p < 1) requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  }
  if ('IntersectionObserver' in window) {
    const cio = new IntersectionObserver((entries) => {
      entries.forEach((e) => { if (e.isIntersecting) { runCounter(e.target); cio.unobserve(e.target); } });
    }, { threshold: 0.6 });
    counters.forEach((c) => cio.observe(c));
  } else counters.forEach(runCounter);

  /* ---------- toast ---------- */
  const toastEl = document.getElementById('toast');
  let toastTimer;
  function toast(msg) {
    toastEl.textContent = msg;
    toastEl.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => toastEl.classList.remove('show'), 2000);
  }

  async function copyEmail() {
    try { await navigator.clipboard.writeText(EMAIL); toast('Email copied ✓'); }
    catch { window.location.href = 'mailto:' + EMAIL; }
  }
  document.getElementById('copyEmail').addEventListener('click', copyEmail);

  /* ---------- duck easter egg ---------- */
  document.getElementById('duck').addEventListener('click', (e) => {
    const d = document.createElement('div');
    d.className = 'duck-fly'; d.textContent = '🦆';
    d.style.left = e.clientX + 'px'; d.style.top = e.clientY + 'px';
    document.body.appendChild(d);
    toast('quack.');
    setTimeout(() => d.remove(), 2500);
  });

  /* ---------- command palette ---------- */
  const palette = document.getElementById('palette');
  const pInput = document.getElementById('paletteInput');
  const pList = document.getElementById('paletteList');
  const go = (sel) => () => document.querySelector(sel).scrollIntoView({ behavior: reduceMotion ? 'auto' : 'smooth' });
  const open = (url) => () => window.open(url, '_blank', 'noopener');

  const commands = [
    { ico: '◎', label: 'About', grp: 'Navigate', run: go('#about') },
    { ico: '◷', label: 'Experience', grp: 'Navigate', run: go('#experience') },
    { ico: '◈', label: 'Projects', grp: 'Navigate', run: go('#projects') },
    { ico: '★', label: 'Achievements', grp: 'Navigate', run: go('#achievements') },
    { ico: '⚙', label: 'Stack', grp: 'Navigate', run: go('#skills') },
    { ico: '✉', label: 'Contact', grp: 'Navigate', run: go('#contact') },
    { ico: '⧉', label: 'Copy email address', grp: 'Action', run: copyEmail },
    { ico: '↗', label: 'Open GitHub', grp: 'Link', run: open('https://github.com/Isaac3176') },
    { ico: '↗', label: 'Open LinkedIn', grp: 'Link', run: open('https://www.linkedin.com/in/isaac-mulugeta/') },
    { ico: '↓', label: 'Download InternPilot', grp: 'Project', run: open('https://github.com/Isaac3176/InternPilot/releases/latest') },
    { ico: '↗', label: 'LiftIQ on GitHub', grp: 'Project', run: open('https://github.com/Isaac3176/LiftIQ') },
    { ico: '▶', label: 'Watch DormFix demo', grp: 'Project', run: open('https://youtube.com/shorts/vQTyi4QuUeg') },
    { ico: '🦆', label: 'Release the duck', grp: 'Fun', run: () => document.getElementById('duck').click() },
  ];
  let filtered = commands, sel = 0, lastFocus = null;

  function renderPalette() {
    const q = pInput.value.trim().toLowerCase();
    filtered = commands.filter((c) => (c.label + ' ' + c.grp).toLowerCase().includes(q));
    sel = Math.min(sel, Math.max(filtered.length - 1, 0));
    pList.innerHTML = filtered.length
      ? filtered.map((c, i) => `<li role="option" data-i="${i}" aria-selected="${i === sel}"><span class="ico">${c.ico}</span>${c.label}<span class="grp">${c.grp}</span></li>`).join('')
      : '<li class="empty">No results</li>';
    const active = pList.querySelector('[aria-selected="true"]');
    if (active) active.scrollIntoView({ block: 'nearest' });
  }

  function openPalette() {
    lastFocus = document.activeElement;
    palette.hidden = false; pInput.value = ''; sel = 0; renderPalette();
    requestAnimationFrame(() => pInput.focus());
  }
  function closePalette() {
    palette.hidden = true;
    if (lastFocus) lastFocus.focus();
  }
  function runSelected() {
    const c = filtered[sel];
    if (!c) return;
    closePalette();
    c.run();
  }

  document.getElementById('openPalette').addEventListener('click', openPalette);
  pInput.addEventListener('input', () => { sel = 0; renderPalette(); });
  pList.addEventListener('click', (e) => {
    const li = e.target.closest('li[data-i]');
    if (li) { sel = +li.dataset.i; runSelected(); }
  });
  pList.addEventListener('pointermove', (e) => {
    const li = e.target.closest('li[data-i]');
    if (li && +li.dataset.i !== sel) { sel = +li.dataset.i; renderPalette(); }
  });
  palette.addEventListener('click', (e) => { if (e.target === palette) closePalette(); });

  const isMac = /Mac|iPhone|iPad/.test(navigator.platform || navigator.userAgent);
  if (isMac) document.querySelector('#openPalette kbd').textContent = '⌘';

  /* ---------- lightbox ---------- */
  const lightbox = document.getElementById('lightbox');
  const lbImg = document.getElementById('lightbox-image');
  document.querySelectorAll('[data-lightbox]').forEach((btn) => {
    btn.addEventListener('click', () => {
      lbImg.src = btn.dataset.lightbox;
      lbImg.alt = btn.querySelector('img')?.alt || '';
      lightbox.hidden = false;
      lightbox.querySelector('.lightbox-close').focus();
    });
  });
  const closeLightbox = () => { lightbox.hidden = true; lbImg.src = ''; };
  lightbox.addEventListener('click', (e) => { if (e.target !== lbImg) closeLightbox(); });

  /* ---------- global keys ---------- */
  window.addEventListener('keydown', (e) => {
    if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') {
      e.preventDefault();
      palette.hidden ? openPalette() : closePalette();
      return;
    }
    if (!palette.hidden) {
      if (e.key === 'Escape') closePalette();
      else if (e.key === 'ArrowDown') { e.preventDefault(); sel = (sel + 1) % Math.max(filtered.length, 1); renderPalette(); }
      else if (e.key === 'ArrowUp') { e.preventDefault(); sel = (sel - 1 + filtered.length) % Math.max(filtered.length, 1); renderPalette(); }
      else if (e.key === 'Enter') { e.preventDefault(); runSelected(); }
      return;
    }
    if (e.key === 'Escape' && !lightbox.hidden) closeLightbox();
    if (e.key === '/' && document.activeElement === document.body) { e.preventDefault(); openPalette(); }
  });
})();
