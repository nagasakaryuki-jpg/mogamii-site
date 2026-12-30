// 積み木の絵があるページの動き
import { $, $$, still } from './site.js?v=482bca24';
import { PLAY } from './forms.js?v=482bca24';
import { Stage } from './stage.js?v=482bca24';

// ---------------------------------------------------------------- 最初の画面：事業ごとの形に、順番に組みかわる
const top = $('#top');
if (top) {
  const links = $$('[data-form]', $('#list')), order = links.map((a) => a.dataset.form), stop = $('#stop');
  const s = new Stage(top, { slot: $('#slot'), form: order[0], theme: 'mist', play: !still });
  let rest = still, held = false;
  const mark = () => links.forEach((a) => a.classList.toggle('is-on', a.dataset.form === s.form));
  const show = (f) => { s.to(f); mark(); };
  mark(); top.classList.toggle('is-still', rest); // 止めているあいだは、いまの絵の名前に線を引いておく
  s.gone = () => links.forEach((a) => { a.classList.remove('is-on'); a.style.removeProperty('--p'); });
  s.after = () => {
    if (rest || held) return;
    const { hold } = PLAY[s.form]; links[order.indexOf(s.form)].style.setProperty('--p', Math.min(1, s.t / hold).toFixed(3));
    if (s.t > hold) { links.forEach((a) => a.style.removeProperty('--p')); show(order[(order.indexOf(s.form) + 1) % order.length]); }
  };
  for (const a of links) {
    const on = () => { held = true; links.forEach((o) => o.style.removeProperty('--p')); show(a.dataset.form); }, off = () => { held = false; if (!rest) s.t = Math.min(s.t, PLAY[s.form].hold - 0.6); s.touch(); };
    a.addEventListener('pointerenter', (e) => { if (e.pointerType === 'mouse') on(); }); a.addEventListener('pointerleave', (e) => { if (e.pointerType === 'mouse') off(); });
    a.addEventListener('focus', () => { if (a.matches(':focus-visible')) on(); }); a.addEventListener('blur', off);
  }
  if (stop && !still) {
    stop.hidden = false;
    stop.addEventListener('click', () => {
      rest = !rest; s.play = !rest; stop.classList.toggle('is-off', rest); top.classList.toggle('is-still', rest); stop.title = rest ? '絵の動きを再開する' : '絵の動きを止める'; stop.setAttribute('aria-label', stop.title);
      links.forEach((o) => o.style.removeProperty('--p')); s.touch();
    });
  }
}

// ---------------------------------------------------------------- そのほかの絵：見えたところで組み上がり、カーソルをのせると動く
const touch = !matchMedia('(hover: hover)').matches;
for (const el of $$('[data-theme]')) {
  const { form, theme, enter, intro } = el.dataset;
  const s = new Stage(el, { slot: $('.stage__p,.phead__slot,.ask__slot', el), form, theme, enter: enter !== undefined, intro: intro !== undefined });
  if (still) continue;
  if (el.matches('.stage,.ask')) new IntersectionObserver((es, io) => { if (es.some((e) => e.isIntersecting)) { s.start(); io.disconnect(); } }, { threshold: 0.35 }).observe(el);
  if (el.matches('.stage')) {
    (el.closest('.card') || el).addEventListener('pointerenter', (e) => { if (e.pointerType === 'mouse') s.once(); });
    if (touch) new IntersectionObserver((es) => { if (es[es.length - 1].isIntersecting) s.once(); }, { rootMargin: '-38% 0px -38% 0px' }).observe(el);
  }
  // 事業内容のページ：目次にカーソルをのせると、頭の部品がその形に組みかわる
  if (el.matches('.phead')) for (const a of $$('.toc a[data-form]')) {
    const on = () => { s.play = true; s.to(a.dataset.form); }, off = () => { s.play = false; s.to(form); };
    a.addEventListener('pointerenter', (e) => { if (e.pointerType === 'mouse') on(); }); a.addEventListener('pointerleave', (e) => { if (e.pointerType === 'mouse') off(); });
    a.addEventListener('focus', () => { if (a.matches(':focus-visible')) on(); }); a.addEventListener('blur', off);
  }
}
