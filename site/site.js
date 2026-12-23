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
