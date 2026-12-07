// 方格纸红蓝笔 · 页面时间轴运行时（page.html 由 wy page 拼出，本文件在 fig/*.js 之前加载）
//
// 时间写法 "句号:比例"：at('16:.5') = 第 16 句念到一半。句号是文案里的真实句号（样片、正片一致）。
// 页面里能用的属性：
//   <section class="scene" data-l="10-25">   这一场覆盖第 10–25 句，前后 0.45 s 淡入淡出
//   data-in="16:.3"  data-out="18:0"          元素淡入（div 还会上移 16 px）/ 淡出
//   <path class="pen" data-in=…>              SVG 线条按笔画写出来（0.9 s）
//   data-on="17:.4"                           到点加 class "on"（下划线、高亮）
//   <div class="route" id="route" data-range="34:0-58:0" data-steps="35=0 37=1 39=2">  路线卡，按句高亮第 k 步
// 图（fig/*.js）：用 at/cl/ease/eio/K/$ 画初始图形，把逐帧更新写成 HOOKS.push(t => {...})。
const D = window.DATA, LN = {}; D.lines.forEach(l => LN[l.n] = l);
const at = s => { const [n, fr] = String(s).split(':'); const L = LN[+n]; if (!L) throw new Error('no line ' + n); return L.start + L.dur * (+fr || 0); };
const cl = x => Math.max(0, Math.min(1, x)), ease = x => { x = cl(x); return 1 - Math.pow(1 - x, 3); }, eio = x => { x = cl(x); return x < .5 ? 2 * x * x : 1 - Math.pow(-2 * x + 2, 2) / 2; };
const $ = id => document.getElementById(id);
// SVG 手写字（楷体 + 纸色描边）
const K = (x, y, s, c, a = 'middle', fs = 30) => `<text x="${x}" y="${y}" text-anchor="${a}" font-family="KaiTi" font-weight="700" font-size="${fs}" fill="${c}" stroke="#fbfaf6" stroke-width="7" paint-order="stroke">${s}</text>`;
const HOOKS = [];

let SC, ELS, ONS, RT = [], RS = 0, RE = 0, route, RSP = [];
function init() {
  document.querySelectorAll('.tex').forEach(e => katex.render(e.dataset.tex, e, { throwOnError: false, strict: false }));
  SC = [...document.querySelectorAll('.scene')].map(e => { const [a, b] = e.dataset.l.split('-').map(Number); return { e, a, b }; }).filter(s => LN[s.a]);
  SC.forEach((s, i) => { s.start = i ? LN[s.a].start - .6 : 0; });
  SC.forEach((s, i) => { s.end = i + 1 < SC.length ? SC[i + 1].start : D.duration; });
  const ok = e => { const s = e.dataset.in || e.dataset.out || e.dataset.on; return !s || LN[+s.split(':')[0]]; };
  ELS = [...document.querySelectorAll('[data-in],[data-out]')].filter(ok).map(e => ({ e, T: e.dataset.in ? at(e.dataset.in) : -1e9, O: e.dataset.out ? at(e.dataset.out) : null, pen: e.classList.contains('pen'), div: e.tagName === 'DIV' && !!e.dataset.in }));
  for (const x of ELS) if (x.pen) { x.L = x.e.getTotalLength(); x.e.style.strokeDasharray = x.L; }
  ONS = [...document.querySelectorAll('[data-on]')].filter(ok).map(e => ({ e, T: at(e.dataset.on) }));
  route = $('route');
  if (route && route.dataset.range) {
    RSP = [...route.children];
    const [a, b] = route.dataset.range.split('-');
    RS = LN[+a.split(':')[0]] ? at(a) - .6 : 0; RE = LN[+b.split(':')[0]] ? at(b) - .6 : D.duration;
    RT = (route.dataset.steps || '').trim().split(/\s+/).filter(Boolean).map(p => { const [n, k] = p.split('='); return { n: +n, k: +k }; }).filter(r => LN[r.n]).map(r => ({ T: LN[r.n].start - .3, k: r.k }));
  }
}
function seek(t) {
  for (const s of SC) { const a = cl((t - s.start) / .45) * cl((s.end - t) / .45); s.e.style.opacity = a; s.e.style.visibility = a > 0 ? 'visible' : 'hidden'; }
  for (const x of ELS) {
    const out = x.O != null ? 1 - ease((t - x.O) / .4) : 1;
    if (x.pen) { const k = ease((t - x.T) / .9); x.e.style.strokeDashoffset = x.L * (1 - k); x.e.style.opacity = (k > 0 ? 1 : 0) * out; }
    else { const k = ease((t - x.T) / .5); x.e.style.opacity = k * out; if (x.div) x.e.style.translate = `0 ${(1 - k) * 16}px`; }
  }
  for (const h of HOOKS) h(t);
  for (const o of ONS) o.e.classList.toggle('on', t >= o.T);
  if (route && RSP.length) { route.style.opacity = cl((t - RS) / .45) * cl((RE - t) / .45); let k = -1; for (const r of RT) if (t >= r.T) k = r.k; RSP.forEach((e, i) => e.classList.toggle('on', i === k)); }
  const ln = D.lines.find(l => t >= l.start - .05 && t < l.start + l.dur + .3); $('subt').textContent = ln ? ln.say : '';
}
let ready = false; window.__duration = D.duration; window.__ready = () => ready; window.__seek = seek;
document.fonts.ready.then(() => {
  init(); ready = true;
  const q = new URLSearchParams(location.search);
  if (q.get('nosub')) $('sub').style.display = 'none';
  if (!q.get('export')) seek(+(q.get('t') || 0));
});
