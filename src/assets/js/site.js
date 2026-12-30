// 全ページ共通：ロゴの目、上の帯、スマートフォンのメニュー、アドレスのコピー

export const $ = (s, r = document) => r.querySelector(s);
export const $$ = (s, r = document) => [...r.querySelectorAll(s)];
export const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
export const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));

// ---------------------------------------------------------------- 目。カーソルや指のほうを見る
const eyes = $$('.eye').map((g) => ({ g, dot: $('.pupil', g), h: +$('rect', g).getAttribute('height') }));
let px = innerWidth * 0.5, py = innerHeight * 0.4, queued = false;
function glance() {
  queued = false;
  for (const { g, dot, h } of eyes) {
    const r = g.getBoundingClientRect(); if (!r.width || r.bottom < -50 || r.top > innerHeight + 50) continue;
    const dx = px - (r.left + r.width / 2), dy = py - (r.top + r.height / 2), d = Math.hypot(dx, dy) || 1, k = Math.min(1, d / 160);
    dot.style.transform = `translate(${(dx / d) * h * 0.25 * k}px,${(dy / d) * h * 0.17 * k}px)`;
  }
}
const see = (x, y) => { px = x; py = y; if (!queued) { queued = true; requestAnimationFrame(glance); } };
addEventListener('pointermove', (e) => see(e.clientX, e.clientY), { passive: true });
addEventListener('pointerdown', (e) => see(e.clientX, e.clientY), { passive: true });
if (!still) {
  const blink = () => { eyes.forEach((e) => e.g.classList.add('is-shut')); setTimeout(() => eyes.forEach((e) => e.g.classList.remove('is-shut')), 130); setTimeout(blink, 3200 + Math.random() * 5200); };
  setTimeout(blink, 2600);
}

// ---------------------------------------------------------------- ページの終わりでは、外側の色をフッターにそろえる
const root = document.documentElement;
addEventListener('scroll', () => root.classList.toggle('is-end', scrollY > 40 && scrollY + innerHeight > root.scrollHeight - 60), { passive: true });

// ---------------------------------------------------------------- 上の帯：下へ進むと隠れ、戻ると出る
const bar = $('#bar'), menu = $('#menu');
if (bar) {
  let last = scrollY;
  addEventListener('scroll', () => {
    const y = scrollY, fixed = bar.classList.contains('is-fixed');
    if (menu && menu.open) { last = y; return; }
    if (!fixed && y > innerHeight * 0.8) { bar.classList.add('is-fixed'); setTimeout(() => bar.classList.add('is-ready'), 60); }
    else if (fixed && y < 6) bar.classList.remove('is-fixed', 'is-ready', 'is-show');
    else if (fixed && Math.abs(y - last) > 4) bar.classList.toggle('is-show', y < last);
    last = y;
  }, { passive: true });
}

// ---------------------------------------------------------------- メニュー：選んだら閉じる。外を押すか Esc でも閉じる
if (menu) {
  menu.addEventListener('click', (e) => { if (e.target.closest('a')) menu.open = false; });
  addEventListener('keydown', (e) => { if (e.key === 'Escape' && menu.open) { menu.open = false; $('summary', menu).focus(); } });
  addEventListener('pointerdown', (e) => { if (menu.open && !menu.contains(e.target)) menu.open = false; });
}

// ---------------------------------------------------------------- アドレスのコピー
const copy = $('#copy');
if (copy && navigator.clipboard) {
  copy.hidden = false;
  copy.addEventListener('click', async () => {
    const say = $('#copied');
    try { await navigator.clipboard.writeText(copy.dataset.mail); say.textContent = 'コピーしました。'; } catch { say.textContent = 'コピーできませんでした。上のアドレスを長押しか、右クリックで選んでください。'; }
    setTimeout(() => { say.textContent = ''; }, 5000);
  });
}
