// Strategy dashboard: cutoff simulator, profit curves, risk-by-score bars, policy comparison and fairness view.
// Data comes from the <script id="sim-data"> block that app.py renders into dashboard.html.
{
const D = JSON.parse(document.getElementById('sim-data').textContent);
const M = D.meta, C = D.currency, R = D.rows, N = R.s.length;
const $ = id => document.getElementById(id);
// the page's language: app.py sends the translation of every string below (empty in English)
const T = (s, v = {}) => (D.t[s] || s).replace(/\{(\w+)\}/g, (m, k) => (k in v ? v[k] : m));
const pct = (v, d = 1) => (v * 100).toFixed(d) + '%';
// all amounts in the data are NT$; C.rate converts them to the currency picked in the top bar
const size = v => { const x = Math.abs(v * C.rate); return x >= 1e6 ? (x / 1e6).toFixed(1) + 'M' : Math.round(x / 1e3) + 'k'; };
const money = v => (v < 0 ? '−' : '') + C.symbol + size(v);
const signed = v => (v >= 0 ? '+' : '−') + C.symbol + size(v);
const color = n => { const t = document.createElement('i'); t.style.color = `var(${n})`; document.body.appendChild(t); const c = getComputedStyle(t).color; t.remove(); return c; };
// theme colours for the charts, read fresh on each draw so light/dark switches apply
// bg is the chart tile behind the marks; loss tints the money-losing zone
const palette = () => ({ ink: color('--ink'), ink2: color('--ink2'), line: color('--line'), s1: color('--s1'), s2: color('--s2'),
                         bg: color('--card'), loss: color('--no-bg') });
function showTip(tip, x, y, w, html) {
  tip.style.opacity = 1;
  tip.style.left = Math.min(Math.max(x, 110), w - 110) + 'px';
  tip.style.top = y + 'px';
  tip.innerHTML = html;
}
const text = (x, y, s, o = {}) => `<text x="${x}" y="${y}" font-size="${o.size || 12}" fill="${o.fill}" text-anchor="${o.anchor || 'start'}"${o.weight ? ` font-weight="${o.weight}"` : ''}>${s}</text>`;

const defaults = { cutoff: M.cutoff, apr: Math.round(M.apr * 100), tax: Math.round(C.tax * 100),
                   cost: Math.round(M.cost * 100), lgd: Math.round(M.lgd * 100) };
// slider id -> the state value it controls (each has an <output id="<id>Out">)
const SLIDERS = [['cut', 'cutoff'], ['apr', 'apr'], ['tax', 'tax'], ['cost', 'cost'], ['lgd', 'lgd']];
// net margin on a good customer's balance: interest after tax, less the cost of funds and servicing
const netMargin = s => s.apr / 100 * (1 - s.tax / 100) - s.cost / 100;
let state = { ...defaults };
// policy results at the current settings, computed once per update() and shared by the charts
let pol = null;

// ---------- sorted orders for the profit curves
const orderSc = [...Array(N).keys()].sort((a, b) => R.s[b] - R.s[a]);
const orderGb = [...Array(N).keys()].sort((a, b) => R.g[a] - R.g[b]);
function cumulate(order) {
  const good = new Float64Array(N + 1), bad = new Float64Array(N + 1), nbad = new Int32Array(N + 1);
  order.forEach((i, k) => {
    good[k + 1] = good[k] + (R.y[i] ? 0 : R.e[i]);
    bad[k + 1] = bad[k] + (R.y[i] ? R.e[i] : 0);
    nbad[k + 1] = nbad[k] + R.y[i];
  });
  return { good, bad, nbad };
}
const cSc = cumulate(orderSc), cGb = cumulate(orderGb);
const totalBad = cSc.nbad[N];
const atK = (c, k, m, l) => ({ k, rate: k / N, profit: m * c.good[k] - l * c.bad[k], bad: k ? c.nbad[k] / k : 0 });

function evalMask(test, m, l) {
  let k = 0, nb = 0, p = 0;
  for (let i = 0; i < N; i++) if (test(i)) { k++; nb += R.y[i]; p += R.y[i] ? -l * R.e[i] : m * R.e[i]; }
  return { k, rate: k / N, bad: k ? nb / k : 0, stopped: (totalBad - nb) / totalBad, profit: p };
}
// with no margin left, no customer is worth approving: the cutoff goes to the top of the scale
const breakEven = (m, l) => m > 0 ? Math.ceil(M.offset + M.factor * Math.log(l / m)) : Infinity;

// ---------- headline figures: the same pass mark and settings as the sliders, so every number on the page agrees
const k90 = Math.round(0.9 * N);
function drawHeadlines() {
  const { m, l, cur, all, rule } = pol;
  $('f1').textContent = `${money(all.profit)} → ${money(cur.profit)}`;
  // a percentage only makes sense against a profitable rule; otherwise show the difference in money
  $('f2').textContent = rule.profit > 0
    ? `${cur.profit >= rule.profit ? '+' : '−'}${pct(Math.abs(cur.profit / rule.profit - 1), 0)}`
    : signed(cur.profit - rule.profit);
  $('f3').textContent = signed(atK(cGb, k90, m, l).profit - atK(cSc, k90, m, l).profit);
}

// ---------- SVG helpers
function frame(svg) {
  const w = svg.clientWidth || 600, h = svg.clientHeight || 320;
  return { w, h, l: 44, r: 16, t: 34, b: 42 };
}
const sx = (f, v, a, b) => f.l + (v - a) / (b - a) * (f.w - f.l - f.r);
const sy = (f, v, a, b) => f.h - f.b - (v - a) / (b - a) * (f.h - f.t - f.b);
function niceTicks(a, b, n) {
  const step = Math.pow(10, Math.floor(Math.log10((b - a) / n)));
  const s = [1, 2, 2.5, 5, 10].map(x => x * step).find(x => (b - a) / x <= n) || step * 10;
  const out = []; for (let v = Math.ceil(a / s) * s; v <= b + 1e-9; v += s) out.push(+v.toFixed(10)); return out;
}

// ---------- chart 1: profit as more customers are approved
let pcCache = null;
function drawProfit() {
  const svg = $('pcSvg'), f = frame(svg), { m, l, cur } = pol;
  const xs = [], sc = [], gb = [];
  for (let q = 30; q <= 100; q++) { const k = Math.round(q / 100 * N); xs.push(q / 100); sc.push(atK(cSc, k, m, l).profit); gb.push(atK(cGb, k, m, l).profit); }
  const mil = v => v * C.rate / 1e6;                  // NT$ -> millions of the chosen currency
  const vals = sc.concat(gb, [cur.profit, 0]).map(mil);
  let lo = Math.min(...vals), hi = Math.max(...vals); const pad = (hi - lo) * 0.1 || 1; lo -= pad; hi += pad;
  const X = v => sx(f, v, 0.3, 1), Y = v => sy(f, mil(v), lo, hi);
  const { ink2, line, s1, s2, ink, bg, loss } = palette();
  const y0 = sy(f, 0, lo, hi), right = f.w - f.r, bottom = f.h - f.b;
  let g = '';
  // the money-losing zone, below zero
  if (y0 < bottom) g += `<rect x="${f.l}" y="${y0}" width="${right - f.l}" height="${bottom - y0}" fill="${loss}" opacity=".55"/>` + text(f.l + 8, bottom - 8, T('Loss'), { fill: ink2 });
  niceTicks(lo, hi, 5).forEach(t => { const y = sy(f, t, lo, hi); g += `<line x1="${f.l}" x2="${right}" y1="${y}" y2="${y}" stroke="${t === 0 ? ink2 : line}" stroke-width="${t === 0 ? 1.2 : 0.8}"/>` + text(f.l - 8, y + 4, t, { fill: ink2, anchor: 'end' }); });
  [0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1].forEach(t => g += text(X(t), bottom + 18, Math.round(t * 100) + '%', { fill: ink2, anchor: 'middle' }));
  g += text(f.l - 36, 14, T('Profit ({symbol} million)', { symbol: C.symbol }), { fill: ink2 });
  g += text((f.l + right) / 2, f.h - 4, T('Share of customers who get credit') + ' →', { fill: ink2, anchor: 'middle' });
  const path = arr => arr.map((v, i) => `${i ? 'L' : 'M'}${X(xs[i]).toFixed(1)},${Y(v).toFixed(1)}`).join('');
  g += `<path d="${path(gb)}" fill="none" stroke="${s2}" stroke-width="2"/><path d="${path(sc)}" fill="none" stroke="${s1}" stroke-width="2.5"/>`;
  // where the scorecard earns the most: labelled above the curve, out of the way of the pass mark
  const ip = sc.indexOf(Math.max(...sc)), px = X(xs[ip]), py = Y(sc[ip]);
  g += `<circle cx="${px}" cy="${py}" r="4" fill="${bg}" stroke="${ink}" stroke-width="1.5"/>`
     + `<line x1="${px}" x2="${px}" y1="${py - 6}" y2="${f.t - 4}" stroke="${ink2}" stroke-width="1"/>` + text(px, f.t - 8, T('Most profit'), { fill: ink, anchor: 'middle', weight: 600 });
  // the visitor's own pass mark: a dot on the curve, named where its line meets zero
  if (cur.rate >= 0.3) {
    const cx = X(cur.rate), cy = Y(cur.profit), ly = Math.min(y0, bottom) - 8;
    g += `<line x1="${cx}" x2="${cx}" y1="${cy + 8}" y2="${bottom}" stroke="${s1}" stroke-width="1.2" stroke-dasharray="3 3"/>`;
    g += `<circle cx="${cx}" cy="${cy}" r="7" fill="${s1}" stroke="${bg}" stroke-width="2.5"/>`;
    g += text(cx + (cx > (f.l + right) / 2 ? -6 : 6), ly, T('Your pass mark'), { fill: ink, anchor: cx > (f.l + right) / 2 ? 'end' : 'start', weight: 600 });
  }
  g += `<line id="pcX" y1="${f.t}" y2="${bottom}" stroke="${ink2}" stroke-width="1" opacity="0"/>`;
  svg.setAttribute('viewBox', `0 0 ${f.w} ${f.h}`);
  svg.innerHTML = g;
  pcCache = { f, xs, sc, gb };
}
$('pcSvg').addEventListener('pointermove', e => {
  if (!pcCache) return;
  const { f, xs, sc, gb } = pcCache, r = $('pcSvg').getBoundingClientRect();
  const q = Math.min(1, Math.max(0.3, 0.3 + (e.clientX - r.left - f.l) / (f.w - f.l - f.r) * 0.7));
  const i = Math.round((q - 0.3) * 100), x = sx(f, xs[i], 0.3, 1);
  const ln = $('pcX'); ln.setAttribute('x1', x); ln.setAttribute('x2', x); ln.setAttribute('opacity', 1);
  showTip($('pcTip'), x, e.clientY - r.top + 40, f.w,
    `<b>${T('Approve {pct} of customers', { pct: Math.round(xs[i] * 100) + '%' })}</b><br>${T('Scorecard: {money}', { money: money(sc[i]) })}<br>${T('AI model: {money}', { money: money(gb[i]) })}`);
});
$('pcSvg').addEventListener('pointerleave', () => { $('pcTip').style.opacity = 0; const l = $('pcX'); if (l) l.setAttribute('opacity', 0); });

// ---------- chart 2: how often customers missed a payment, by score group
// 10-point score groups; thin groups at the ends are merged so every bar stands on at least 40 people
const BAND = 10, MIN_N = 40;
const bands = (() => {
  const sMin = Math.min(...R.s), sMax = Math.max(...R.s), first = Math.floor(sMin / BAND) * BAND;
  const raw = [];
  for (let lo = first; lo <= sMax; lo += BAND) raw.push({ lo, hi: lo + BAND - 1, n: 0, bad: 0 });
  for (let i = 0; i < N; i++) { const b = raw[Math.floor((R.s[i] - first) / BAND)]; b.n++; b.bad += R.y[i]; }
  const out = [];
  for (const b of raw) {
    const last = out[out.length - 1];
    if (last && last.n < MIN_N) { last.hi = b.hi; last.n += b.n; last.bad += b.bad; } else out.push({ ...b });
  }
  const tail = out[out.length - 1];
  if (out.length > 1 && tail.n < MIN_N) { const prev = out[out.length - 2]; prev.hi = tail.hi; prev.n += tail.n; prev.bad += tail.bad; out.pop(); }
  out.forEach(b => b.rate = b.bad / b.n);
  return out;
})();
// a bar anchored flat on the baseline, with rounded top corners (rl, rr: left and right radius)
const bar = (x, y, w, h, rl, rr) => {
  rl = Math.min(rl, w / 2, h); rr = Math.min(rr, w / 2, h);
  return `M${x},${y + h}V${y + rl}Q${x},${y} ${x + rl},${y}H${x + w - rr}Q${x + w},${y} ${x + w},${y + rr}V${y + h}Z`;
};
let sdCache = null;
function drawRisk() {
  const svg = $('sdSvg'), f = frame(svg), a = bands[0].lo, b = bands[bands.length - 1].hi + 1;
  f.t += 18;                                     // room for the axis title above the pass-mark label
  const top = Math.ceil(Math.max(...bands.map(d => d.rate)) * 10) / 10;
  const X = v => sx(f, v, a, b), Y = v => sy(f, v, 0, top);
  const { ink2, line, s1, ink } = palette(), cut = state.cutoff, bottom = f.h - f.b;
  let g = '';
  niceTicks(0, top, 4).forEach(t => { const y = Y(t); g += `<line x1="${f.l}" x2="${f.w - f.r}" y1="${y}" y2="${y}" stroke="${line}" stroke-width="0.8"/>` + text(f.l - 8, y + 4, Math.round(t * 100), { fill: ink2, anchor: 'end' }); });
  g += text(f.l - 36, 14, T('Out of 100 customers, how many missed a payment'), { fill: ink2 });
  bands.forEach(d => {
    // 2px gap between neighbouring bars; a bar the pass mark cuts through is split in two colours
    const x0 = X(d.lo) + 1, x1 = X(d.hi + 1) - 1, y = Y(d.rate), h = bottom - y, xc = Math.min(Math.max(X(cut), x0), x1);
    if (xc > x0) g += `<path d="${bar(x0, y, xc - x0, h, 4, xc < x1 ? 0 : 4)}" fill="${ink2}" opacity=".45"/>`;
    if (xc < x1) g += `<path d="${bar(xc, y, x1 - xc, h, xc > x0 ? 0 : 4, 4)}" fill="${s1}"/>`;
  });
  niceTicks(a, b, 6).forEach(t => g += text(X(t), bottom + 18, t, { fill: ink2, anchor: 'middle' }));
  g += text((f.l + f.w - f.r) / 2, f.h - 4, T('Score'), { fill: ink2, anchor: 'middle' });
  // the pass mark, with which side is which
  const xcut = X(cut);
  g += `<line x1="${xcut}" x2="${xcut}" y1="${f.t - 8}" y2="${bottom}" stroke="${ink}" stroke-width="1.5"/>`;
  g += text(xcut - 6, f.t + 6, '← ' + T('Turned down'), { fill: ink, anchor: 'end' }) + text(xcut + 6, f.t + 6, T('Keep their credit') + ' →', { fill: ink });
  g += text(xcut, f.t - 12, T('Pass mark {cutoff}', { cutoff: cut }), { fill: ink, anchor: 'middle', weight: 600 });
  svg.setAttribute('viewBox', `0 0 ${f.w} ${f.h}`);
  svg.innerHTML = g;
  sdCache = { f, a, b };
}
$('sdSvg').addEventListener('pointermove', e => {
  if (!sdCache) return;
  const { f, a, b } = sdCache, r = $('sdSvg').getBoundingClientRect(), px = e.clientX - r.left;
  const v = a + (px - f.l) / (f.w - f.l - f.r) * (b - a);
  const d = bands.find(d => v >= d.lo && v < d.hi + 1) || (v < a ? bands[0] : bands[bands.length - 1]);
  const side = d.hi < state.cutoff ? T('turned down at this pass mark') : d.lo >= state.cutoff ? T('keep their credit at this pass mark') : '';
  showTip($('sdTip'), px, e.clientY - r.top + 40, f.w,
    `<b>${T('Scores {from} to {to}', { from: d.lo, to: d.hi })}</b><br>${T('{n} customers', { n: d.n.toLocaleString() })}<br>${T('{k} in 100 missed a payment', { k: Math.round(d.rate * 100) })}${side ? '<br>' + side : ''}`);
});
$('sdSvg').addEventListener('pointerleave', () => $('sdTip').style.opacity = 0);

// ---------- policy comparison rows
function drawPolicies() {
  const { m, l, cur, all, rule } = pol;
  const gbs = atK(cGb, cur.k, m, l);
  const sub = p => T('{rate} approved · {bad} miss a payment', { rate: pct(p.rate), bad: pct(p.bad) });
  const rows = [
    [T('Say yes to everyone'), all.profit, sub({ rate: 1, bad: all.bad }), ''],
    [T('Simple rule: no to anyone already late'), rule.profit, sub(rule), ''],
    [T('Scorecard, pass mark {cutoff}', { cutoff: state.cutoff }), cur.profit, sub(cur), 's1'],
    [T('AI model, approving the same number'), gbs.profit, sub(gbs), 's2'],
  ];
  const mx = Math.max(...rows.map(r => r[1]), 1);
  $('pol').innerHTML = `<h3>${T('Profit for each way of deciding, at these settings')}</h3>` + rows.map(([n, p, s, cls]) =>
    `<div class="prow"><div>${n}<small>${s}</small></div><div class="bar"><i class="${cls}" style="width:${Math.max(0, p / mx * 100).toFixed(1)}%"></i></div><div class="val num">${money(p)}</div></div>`).join('');
}

// ---------- fairness
const groups = [
  [T('Gender'), [[T('Female'), i => R.sex[i] === 2], [T('Male'), i => R.sex[i] === 1]]],
  [T('Age'), [[T('Under 30'), i => R.age[i] === 0], [T('30 to 44'), i => R.age[i] === 1], [T('45 and over'), i => R.age[i] === 2]]],
];
function drawFair() {
  $('fair').innerHTML = groups.map(([title, levels]) => {
    const stats = levels.map(([name, test]) => {
      let n = 0, a = 0, ab = 0, nb = 0;
      for (let i = 0; i < N; i++) if (test(i)) { n++; nb += R.y[i]; if (R.s[i] >= state.cutoff) { a++; ab += R.y[i]; } }
      return { name, n, rate: a / n, badA: a ? ab / a : 0, base: nb / n };
    });
    const best = Math.max(...stats.map(s => s.rate));
    return `<div><h3>${title}</h3>` + stats.map(s => `<div class="frow"><span>${s.name}</span><div class="bar"><i style="width:${(s.rate * 100).toFixed(1)}%"></i></div><b class="num">${pct(s.rate, 0)}</b><small>${T('{badA} of those approved miss a payment ({base} of the whole group) · {ratio} vs best-treated group · {n} customers', { badA: pct(s.badA), base: pct(s.base), ratio: (s.rate / best).toFixed(2), n: s.n.toLocaleString() })}</small></div>`).join('') + '</div>';
  }).join('');
}

// ---------- main update
function update() {
  const m = netMargin(state), l = state.lgd / 100, be = breakEven(m, l);
  for (const [id, key] of SLIDERS) { $(id).value = state[key]; $(id + 'Out').textContent = state[key] + (key === 'cutoff' ? '' : '%'); }
  $('marginNote').textContent = T('So each good customer earns the lender {pct} of what they owe (interest after tax, minus costs)', { pct: pct(m) });
  $('cutNote').textContent = m > 0
    ? T('Best pass mark at these settings: {cut} (approve anyone with less than a {pct} chance of missing a payment)', { cut: be, pct: pct(m / (m + l)) })
    : T('At these settings interest after tax doesn\'t cover the costs, so no customer is worth approving.');
  pol = { m, l, cur: evalMask(i => R.s[i] >= state.cutoff, m, l), all: evalMask(() => true, m, l), rule: evalMask(i => R.r[i] === 1, m, l) };
  const { cur, all } = pol;
  $('kA').textContent = pct(cur.rate); $('kA2').textContent = T('{k} of {n} customers', { k: cur.k.toLocaleString(), n: N.toLocaleString() });
  $('kB').textContent = pct(cur.bad); $('kB2').textContent = T('compared with {pct} if everyone is approved', { pct: pct(all.bad) });
  $('kC').textContent = pct(cur.stopped, 0); $('kC2').textContent = T('of the {n} customers who did miss a payment', { n: totalBad.toLocaleString() });
  $('kD').textContent = money(cur.profit); $('kD2').textContent = T('{money} compared with saying yes to everyone', { money: signed(cur.profit - all.profit) });
  drawHeadlines(); redrawCharts(); drawPolicies(); drawFair();
}
function redrawCharts() { if (pol) { drawProfit(); drawRisk(); } }
for (const [id, key] of SLIDERS) $(id).addEventListener('input', e => { state[key] = +e.target.value; update(); });
$('be').addEventListener('click', () => {
  const cut = $('cut');
  state.cutoff = Math.min(Math.max(breakEven(netMargin(state), state.lgd / 100), +cut.min), +cut.max);
  update();
});
$('reset').addEventListener('click', () => { Object.assign(state, defaults); update(); });
const ro = new ResizeObserver(redrawCharts);
ro.observe($('pcSvg')); ro.observe($('sdSvg'));
new MutationObserver(redrawCharts).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
matchMedia('(prefers-color-scheme: dark)').addEventListener('change', redrawCharts);
update();
}
