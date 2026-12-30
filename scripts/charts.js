/* 共用圖表元件：分組長條圖、折線圖，含滑鼠/觸控提示。無外部相依，可離線開啟。 */
const COLORS = ["var(--s1)", "var(--s2)", "var(--s3)"];
const NS = "http://www.w3.org/2000/svg";
function el(tag, attrs, parent, text) {
  const e = document.createElementNS(NS, tag);
  for (const k in attrs) e.setAttribute(k, attrs[k]);
  if (text !== undefined) e.textContent = text;
  if (parent) parent.appendChild(e);
  return e;
}
const tip = document.createElement("div");
tip.id = "tip";
document.addEventListener("DOMContentLoaded", () => document.body.appendChild(tip));
function showTip(ev, lines) {
  tip.replaceChildren(...lines.map((t, i) => { const d = document.createElement(i ? "div" : "b"); d.textContent = t; return d; }));
  tip.style.display = "block";
  const w = tip.offsetWidth, h = tip.offsetHeight;
  tip.style.left = Math.max(4, Math.min(ev.clientX + 12, innerWidth - w - 6)) + "px";
  tip.style.top = Math.max(4, ev.clientY - h - 12) + "px";
}
function hideTip() { tip.style.display = "none"; }
addEventListener("scroll", hideTip, { passive: true });
function hover(node, lines) {
  node.addEventListener("pointermove", e => showTip(e, lines));
  node.addEventListener("pointerdown", e => showTip(e, lines));
  node.addEventListener("pointerleave", hideTip);
}
function legend(box, names) {
  if (names.length < 2) return;
  const d = document.createElement("div"); d.className = "legend";
  names.forEach((n, i) => { const s = document.createElement("span"); const k = document.createElement("i"); k.style.background = COLORS[i]; s.append(k, n); d.append(s); });
  box.append(d);
}
function niceMax(v) { const p = 10 ** Math.floor(Math.log10(v || 1)); return [1, 1.5, 2, 3, 4, 5, 6, 8, 10].map(m => m * p).find(m => m >= v - 1e-9); }
const fmt = (v, d) => v === null ? "—" : Number(v).toLocaleString("en-US", { minimumFractionDigits: d, maximumFractionDigits: d });

/* 分組長條圖。o = {cats, series:[{name, values, extra}], unit, digits, xlabel, ylabel, labels} */
function bars(id, o) {
  const box = document.getElementById(id); box.replaceChildren(); legend(box, o.series.map(s => s.name));
  const W = 720, H = 320, L = 52, R = 10, T = 20, B = 58, n = o.cats.length, k = o.series.length;
  const max = niceMax(Math.max(...o.series.flatMap(s => s.values.map(v => v || 0))));
  const svg = el("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": o.title || "" }, box);
  const y = v => T + (H - T - B) * (1 - v / max), step = (W - L - R) / n, gap = Math.min(step * .22, 24), bw = Math.min((step - gap) / k, 60);
  for (let i = 0; i <= 4; i++) { const v = max * i / 4; el("line", { x1: L, x2: W - R, y1: y(v), y2: y(v), class: "grid" }, svg); el("text", { x: L - 6, y: y(v) + 4, "text-anchor": "end" }, svg, fmt(v, max < 4 ? 2 : (max % 4 ? 1 : 0))); }
  const every = Math.ceil(n / 12);
  o.cats.forEach((c, i) => {
    const cx = L + step * (i + .5);
    if (i % every === 0) el("text", { x: cx, y: H - B + 18, "text-anchor": "middle" }, svg, c);
    o.series.forEach((s, j) => {
      const v = s.values[i]; if (v === null) return;
      const x = cx - bw * k / 2 + bw * j, w = Math.max(bw - 2, 1), h = y(0) - y(v), r = Math.min(4, w / 2, h);
      const p = el("path", { d: `M${x},${y(0)}v${-(h - r)}q0,${-r} ${r},${-r}h${w - 2 * r}q${r},0 ${r},${r}v${h - r}z`, style: `fill:${COLORS[j]}` }, svg);
      if (o.labels) el("text", { x: x + w / 2, y: y(v) - 5, "text-anchor": "middle", class: "val" }, svg, fmt(v, o.digits));
      const hit = el("rect", { x, y: T, width: w, height: H - T - B, fill: "transparent" }, svg);
      hover(hit, [`${c}`, `${s.name}：${fmt(v, o.digits)}${o.unit || ""}`].concat(s.extra ? [s.extra[i]] : []));
    });
  });
  el("text", { x: (L + W - R) / 2, y: H - 10, "text-anchor": "middle" }, svg, o.xlabel || "");
  el("text", { x: L, y: 11 }, svg, o.ylabel || "");
}

/* 折線圖。o = {series:[{name, pts:[[x,y,提示]], dots, line, step}], x:[min,max], y:[min,max], diag, xlabel, ylabel, xt, yt} */
function lines(id, o) {
  const box = document.getElementById(id); box.replaceChildren(); legend(box, o.series.map(s => s.name));
  const W = 720, H = o.h || 360, L = 58, R = 16, T = 22, B = 52;
  const svg = el("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": o.title || "" }, box);
  const X = v => L + (W - L - R) * (v - o.x[0]) / (o.x[1] - o.x[0]), Y = v => T + (H - T - B) * (1 - (v - o.y[0]) / (o.y[1] - o.y[0]));
  o.yt.forEach(v => { el("line", { x1: L, x2: W - R, y1: Y(v), y2: Y(v), class: "grid" }, svg); el("text", { x: L - 6, y: Y(v) + 4, "text-anchor": "end" }, svg, fmt(v, o.yd ?? 1)); });
  o.xt.forEach(v => el("text", { x: X(v), y: H - B + 18, "text-anchor": "middle" }, svg, fmt(v, o.xd ?? 1)));
  if (o.diag) el("line", { x1: X(o.x[0]), y1: Y(o.x[0]), x2: X(o.x[1]), y2: Y(o.x[1]), class: "ref" }, svg);
  o.series.forEach((s, j) => {
    if (s.line !== false) el("polyline", { points: s.pts.map(p => X(p[0]) + "," + Y(p[1])).join(" "), style: `fill:none;stroke:${COLORS[j]};stroke-width:2` }, svg);
    if (s.dots) s.pts.forEach(p => {
      el("circle", { cx: X(p[0]), cy: Y(p[1]), r: 5, style: `fill:${COLORS[j]};stroke:var(--surface);stroke-width:2` }, svg);
      hover(el("circle", { cx: X(p[0]), cy: Y(p[1]), r: 15, fill: "transparent" }, svg), p[2]);
    });
  });
  if (o.cross) {  /* 十字準線：讀取最接近的 x */
    const v = el("line", { y1: T, y2: H - B, class: "ref", visibility: "hidden" }, svg), hit = el("rect", { x: L, y: T, width: W - L - R, height: H - T - B, fill: "transparent" }, svg), P = o.series[0].pts;
    const f = e => { const b = svg.getBoundingClientRect(), x = o.x[0] + ((e.clientX - b.left) * W / b.width - L) / (W - L - R) * (o.x[1] - o.x[0]); let q = P[0]; for (const p of P) if (Math.abs(p[0] - x) < Math.abs(q[0] - x)) q = p; v.setAttribute("x1", X(q[0])); v.setAttribute("x2", X(q[0])); v.setAttribute("visibility", "visible"); showTip(e, q[2]); };
    hit.addEventListener("pointermove", f); hit.addEventListener("pointerdown", f); hit.addEventListener("pointerleave", () => { hideTip(); v.setAttribute("visibility", "hidden"); });
  }
  el("text", { x: (L + W - R) / 2, y: H - 10, "text-anchor": "middle" }, svg, o.xlabel || "");
  el("text", { x: L, y: 12 }, svg, o.ylabel || "");
}
