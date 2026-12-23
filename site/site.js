// Phone menu and current-page marker for the shared nav.
(() => {
  const nav = document.querySelector('nav.site');
  if (!nav) return;
  const btn = nav.querySelector('.menu');
  const set = (open) => { nav.classList.toggle('open', open); if (btn) btn.setAttribute('aria-expanded', String(open)); };
  if (btn) btn.addEventListener('click', () => set(!nav.classList.contains('open')));
  nav.querySelectorAll('.links a').forEach((a) => a.addEventListener('click', () => set(false)));
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && nav.classList.contains('open')) { set(false); btn && btn.focus(); } });
  const norm = (p) => (p.replace(/\.html$/, '').replace(/\/index$/, '/') || '/');
  const here = norm(location.pathname);
  nav.querySelectorAll('.links a').forEach((a) => {
    if (a.getAttribute('href').includes('#')) return;
    const h = norm(a.getAttribute('href').split('#')[0]);
    if (h === here || (h !== '/' && here.startsWith(h + '/'))) a.setAttribute('aria-current', 'page');
  });
})();

// Length units: anything marked data-cm shows in the chosen unit; data-u shows the unit name (data-u="per" shows in/360).
(() => {
  if (!window.U) return;
  const apply = () => {
    document.querySelectorAll('[data-cm]').forEach((e) => { const d = e.dataset.d ? +e.dataset.d : 1; e.textContent = U.f(+e.dataset.cm, d); });
    document.querySelectorAll('[data-u]').forEach((e) => { e.textContent = e.dataset.u === 'per' ? U.per : U.unit; });
    document.querySelectorAll('.unit button').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.unit === U.unit)));
  };
  document.querySelectorAll('.unit button').forEach((b) => b.addEventListener('click', () => U.set(b.dataset.unit)));
  addEventListener('unitchange', apply);
  apply();
})();
