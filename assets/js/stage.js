// 積み木の絵を、ページの中で動かす。
// 描くところ（WebGL）は1つだけ用意し、できた絵を、それぞれの場所の canvas へ写す。
// WebGL2 が使えないときや、準備ができるまでは、下に敷いた画像が見えている。
import { Blocks } from './blocks.js?v=482bca24';
import { BIG, FORMS, IDS, PLAY, THEMES } from './forms.js?v=482bca24';
import { clamp, still } from './site.js?v=482bca24';

const FRAME = [15.2, 12.16]; // 絵ひとつぶんの枠。下に敷く画像と同じ
const MOVE = 0.84, WAIT = 0.34, TOTAL = MOVE + WAIT; // 形が変わるときの長さ（秒）
const EYE = 22; // 目の高さ
const KEYS = ['x', 'y', 'a', 'w', 'h', 'r', 'z', 'd'];
const back = (t) => { const c = 1.15; t *= 2; return t < 1 ? (t * t * ((c + 1) * t - c)) / 2 : ((t -= 2) * t * ((c + 1) * t + c) + 2) / 2; }; // 少しためて、少し行きすぎる
const soft = (t) => t * t * t * (t * (t * 6 - 15) + 10);

/** 下の部品が上がったぶん、その上に載っている部品も上げる */
function carry(list, rise) {
  const half = (q) => { const c = Math.abs(Math.cos(q.a)), n = Math.abs(Math.sin(q.a)); return [(c * q.w + n * q.h) / 2, (n * q.w + c * q.h) / 2]; };
  const size = list.map(half), order = list.map((q, i) => i).filter((i) => !list[i].hid).sort((i, j) => list[i].z - list[j].z);
  order.forEach((i, n) => {
    const q = list[i];
    for (const j of order.slice(0, n)) {
      const o = list[j], top = o.z + o.d; if (rise[j] < 0.01 || top >= q.z + q.d) continue;
      if (Math.abs(q.x - o.x) < size[i][0] + size[j][0] - 0.05 && Math.abs(q.y - o.y) < size[i][1] + size[j][1] - 0.05) rise[i] = Math.max(rise[i], rise[j] - Math.max(0, q.z - top));
    }
  });
}

let art = null, dead = false, raf = 0, last = 0, slow = 0, heavy = 0, fine = 1, lost = 0;
const all = [];
export const EYES = new Set(['mail', 'corp', 'lost']); // 目のある絵

/** 動く絵を外して、下に敷いた画像を見せる */
function cover() { cancelAnimationFrame(raf); raf = 0; for (const s of all) { s.shown = false; s.el.classList.remove('is-live'); } }
function giveUp() { dead = true; cover(); for (const s of all) if (s.gone) s.gone(); }
function begin() { art = new Blocks(); art.canvas.addEventListener('webglcontextlost', renew); }
/** ブラウザに描画を止められたとき（スマートフォンで長く裏に置いたときなど）は、画面に戻ってからつくり直す */
function renew() {
  art = null; cover(); if (++lost > 3) { giveUp(); return; }
  const again = () => { if (document.hidden) { document.addEventListener('visibilitychange', again, { once: true }); return; } try { begin(); for (const s of all) s.touch(); } catch { giveUp(); } };
  setTimeout(again, 500);
}
function wake() { if (!raf && !dead && art) { last = performance.now(); raf = requestAnimationFrame(loop); } }
function loop(now) {
  raf = 0; if (dead) return;
  try {
    if (!art.ready()) { raf = requestAnimationFrame(loop); last = now; return; }
    const gap = now - last, dt = Math.min(0.05, gap / 1000); last = now;
    let busy = false;
    for (const s of all) if (s.seen && s.step(dt)) busy = true;
    // 描くのがまったく追いつかない機械では、画像に戻す。少し遅れるくらいなら、細かさを下げる
    if (busy && gap > 60) { if (++heavy > 14) { giveUp(); return; } } else if (heavy > 0) heavy -= 0.5;
    if (busy && gap > 24 && gap < 200) { if (++slow > 24 && fine > 0.55) { fine *= 0.8; slow = 0; all.forEach((s) => s.measure()); } } else if (slow > 0) slow -= 0.25;
    if (busy) raf = requestAnimationFrame(loop);
  } catch { giveUp(); }
}

export class Stage {
  /** el：canvas を敷くところ。slot：絵の枠をおさめるところ */
  constructor(el, { slot = el, form, theme = 'mist', play = false, enter = false, intro = false }) {
    Object.assign(this, { el, slot, form, play, theme: THEMES[theme], t: play ? 0 : PLAY[form].rest, until: 0, tr: TOTAL, from: null, seen: false, dirty: true, wait: false });
    this.look = [0, 0, 1]; this.goal = [0, 0]; this.eye = [0, 0]; this.eyeTo = [0, 0]; this.at = null; this.wave = null; this.lift = new Float32Array(IDS.length);
    if (dead) return;
    if (!art) { try { begin(); } catch { giveUp(); return; } }
    const c = this.canvas = document.createElement('canvas'); c.className = 'stage__c'; c.setAttribute('aria-hidden', 'true');
    this.ctx = c.getContext('2d', { alpha: false }); el.append(c);
    if (!still && el.getBoundingClientRect().top > innerHeight) { if (enter) this.scatter(); if (intro) { this.t = 0; this.wait = true; } }
    all.push(this);
    const ro = new ResizeObserver(() => this.measure()); ro.observe(el); if (slot !== el) ro.observe(slot);
    new IntersectionObserver((es) => { this.seen = es[es.length - 1].isIntersecting; if (this.seen) this.touch(); }).observe(el);
    if (EYES.has(form) && !still) this.blink();
    if (!still) this.listen();
  }

  touch() { this.dirty = true; wake(); }

  measure() {
    const a = this.el.getBoundingClientRect(), b = this.slot.getBoundingClientRect(); if (!a.width || !b.width) return;
    const k = this.k = Math.max(FRAME[0] / b.width, FRAME[1] / b.height), cx = b.left + b.width / 2 - a.left, cy = b.top + b.height / 2 - a.top;
    const px = Math.min(2, devicePixelRatio || 1) * fine; this.mid = [cx, cy];
    // 描くのは、枠のまわりだけ。その外は、机の色で塗っておく
    const x0 = Math.max(0, Math.floor(cx - (FRAME[0] / 2 + 3) / k)), x1 = Math.min(a.width, Math.ceil(cx + (FRAME[0] / 2 + 3) / k)), y0 = Math.max(0, Math.floor(cy - (FRAME[1] / 2 + 3) / k)), y1 = Math.min(a.height, Math.ceil(cy + (FRAME[1] / 2 + 3) / k));
    const w = Math.round((x1 - x0) * px), h = Math.round((y1 - y0) * px), c = this.canvas; if (w < 2 || h < 2) return;
    c.width = Math.round(a.width * px); c.height = Math.round(a.height * px);
    const g = this.theme.ground.map((v) => Math.round(255 * (v <= 0.0031308 ? v * 12.92 : 1.055 * v ** (1 / 2.4) - 0.055)));
    this.ctx.fillStyle = `rgb(${g})`; this.ctx.fillRect(0, 0, c.width, c.height);
    this.area = { x: Math.round(x0 * px), y: Math.round(y0 * px), w, h, view: { x: ((x0 + x1) / 2 - cx) * k, y: -((y0 + y1) / 2 - cy) * k, hw: ((x1 - x0) / 2) * k, hh: ((y1 - y0) / 2) * k } };
    this.touch();
  }

  // -------------------------------------------------------------- 動かし方
  /** 別の形に組みかえる */
  to(form) {
    if (form === this.form) return;
    if (still) { this.form = form; this.t = PLAY[form].rest; this.touch(); return; }
    this.from = this.now || null; this.form = form; this.t = 0; this.tr = this.from ? 0 : TOTAL; this.touch();
  }
  /** ひとまわりだけ動かす */
  once() { if (!still && !this.play && !this.wait && this.t >= this.until) { this.until = this.t + PLAY[this.form].len; this.touch(); } }
  /** 枠の外に散らしておく。start() で集まってくる */
  scatter() {
    const f = FORMS[this.form](0, this.look);
    this.from = IDS.map((id, i) => {
      const q = f[id], n = Math.sin(i * 91.7 + this.form.length * 13.1) * 43758.5, r = n - Math.floor(n), a = Math.atan2(q.y * 1.3 + 0.2, q.x + 0.1) + (r - 0.5) * 0.7;
      return q.hid ? { ...q } : { ...q, x: q.x + Math.cos(a) * 17, y: q.y + Math.sin(a) * 15, a: q.a + (r - 0.5) * 2.2 };
    });
    this.t = 0; this.tr = 0; this.wait = true;
  }
  start() { if (this.wait) { this.wait = false; this.until = PLAY[this.form].len + PLAY[this.form].rest; this.touch(); } }
  blink() { setTimeout(() => { this.shut = 0.2; if (this.seen) this.touch(); this.blink(); }, 2400 + Math.random() * 4200); }

  listen() {
    const pos = (e) => { const r = this.el.getBoundingClientRect(); return [(e.clientX - r.left - this.mid[0]) * this.k, -(e.clientY - r.top - this.mid[1]) * this.k]; };
    this.el.addEventListener('pointermove', (e) => { if (e.pointerType !== 'mouse' || !this.k) return; const p = this.at = pos(e); this.eyeTo = [clamp(p[0] * 0.55, -6, 6), clamp(p[1] * 0.55, -5, 5)]; wake(); this.dirty = true; }, { passive: true });
    this.el.addEventListener('pointerleave', () => { this.at = null; this.eyeTo = [0, 0]; this.touch(); });
    this.el.addEventListener('pointerdown', (e) => { if (!this.k || e.target.closest('a,button')) return; this.wave = { p: pos(e), t: 0 }; this.touch(); }, { passive: true });
    if (EYES.has(this.form)) addEventListener('pointermove', (e) => { if (!this.seen || !this.k) return; const p = pos(e), d = Math.hypot(p[0], p[1] - 3) || 1, s = Math.min(1, d / 5); this.goal = [(p[0] / d) * s, ((p[1] - 3) / d) * s]; this.touch(); }, { passive: true });
  }

  // -------------------------------------------------------------- 1コマ
  /** 動いているあいだ true を返す */
  step(dt) {
    let busy = this.dirty; this.dirty = false;
    if (this.tr < TOTAL && !this.wait) { this.tr += dt; busy = true; }
    else if (!this.wait) { this.from = null; if (this.play || this.t < this.until) { this.t += dt; busy = true; } }
    const f = 1 - Math.exp(-dt * 6), near = (a, b, e = 0.004) => Math.abs(a - b) > e;
    for (const i of [0, 1]) {
      if (near(this.eye[i], this.eyeTo[i])) busy = true; this.eye[i] += (this.eyeTo[i] - this.eye[i]) * f;
      if (near(this.look[i], this.goal[i])) busy = true; this.look[i] += (this.goal[i] - this.look[i]) * f * 1.3;
    }
    if (this.shut > 0) { this.shut -= dt; busy = true; } this.look[2] = this.shut > 0 ? 0 : 1;
    if (this.wave) { this.wave.t += dt; busy = true; if (this.wave.t > 1.3) this.wave = null; }
    // カーソルの近くの部品と、クリックの波が通ったところの部品を持ち上げる
    const list = this.pose(), eyes = EYES.has(this.form);
    const rise = list.map((q, i) => {
      let up = q.up; if (BIG.has(IDS[i]) || q.hid) return up;
      if (this.at && !eyes) up += 0.8 * Math.exp(-(Math.max(0, Math.abs(q.x - this.at[0]) - q.w / 2) ** 2 + Math.max(0, Math.abs(q.y - this.at[1]) - q.h / 2) ** 2) / 1.5);
      if (this.wave) up += 1.9 * Math.exp(-((Math.hypot(q.x - this.wave.p[0], q.y - this.wave.p[1]) - this.wave.t * 11) ** 2) / 3) * (1 - this.wave.t / 1.3);
      return up;
    });
    carry(list, rise);
    list.forEach((q, i) => { const go = rise[i] - q.up - this.lift[i]; if (Math.abs(go) > 0.004) busy = true; this.lift[i] += go * (1 - Math.exp(-dt * (this.from && go > 0 ? 34 : 11))); q.z += q.up + this.lift[i]; });
    if (busy && this.area) this.paint(list);
    if (busy && this.after) this.after(this);
    return busy;
  }

  /** いまの並び。形が変わるときは、下の部品から順に、持ち上げて運ぶ（up が、持ち上げる高さ） */
  pose() {
    const f = FORMS[this.form](this.t, this.look), c = this.theme.color;
    const list = IDS.map((id, i) => {
      const q = f[id], a = this.from && this.from[i]; if (!a) return { ...q, c: c[i], up: 0 };
      const wait = WAIT * (BIG.has(id) ? 0 : clamp(0.25 + 0.5 * Math.min(1, q.z) + 0.25 * ((i * 7) % 5) / 4)), u = clamp((this.tr - wait) / MOVE), e = BIG.has(id) ? soft(u) : back(u), p = { ...q, c: c[i] };
      for (const k of KEYS) p[k] = a[k] + (q[k] - a[k]) * e;
      p.w = Math.max(0.05, p.w); p.h = Math.max(0.05, p.h); p.d = Math.max(0.05, p.d);
      p.z = Math.max(0, p.z); p.up = Math.sin(Math.PI * u) * Math.min(1.5, Math.hypot(q.x - a.x, q.y - a.y) * (BIG.has(id) ? 0.05 : 0.24));
      return p;
    });
    this.now = list.map((q) => ({ ...q, z: q.z + q.up }));
    return list;
  }

  paint(list) {
    const { area: r, ctx, canvas: c } = this;
    art.draw(list, r.w, r.h, r.view, [this.eye[0], this.eye[1], EYE], this.theme.ground);
    ctx.drawImage(art.canvas, 0, art.canvas.height - r.h, r.w, r.h, r.x, r.y, r.w, r.h);
    if (!this.shown) { this.shown = true; this.el.classList.add('is-live'); }
  }
}
