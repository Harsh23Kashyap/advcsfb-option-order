interface Interval { count: number; n: number; estimate: number; ci95: [number, number]; decision?: string }

const NS = "http://www.w3.org/2000/svg";
const MAX = 0.7;
const fmt = (v: number) => v.toFixed(3);

/* Wide: row labels to the left of each interval. Narrow (under 480px): labels above each row, so the chart fits a phone without scrolling. */
const LAYOUTS = {
  wide: { W: 560, H: 236, left: 150, right: 20, top: 40, bottom: 200, rows: [92, 160], labelDx: 0, labelDy: [-4, 16] },
  narrow: { W: 360, H: 258, left: 14, right: 16, top: 40, bottom: 222, rows: [104, 182], labelDx: 0, labelDy: [-38, -38] },
};

function node(tag: string, attrs: Record<string, string | number>, text?: string): SVGElement {
  const n = document.createElementNS(NS, tag);
  for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, String(v));
  if (text !== undefined) n.textContent = text;
  return n;
}

function draw(kind: keyof typeof LAYOUTS, primary: Interval, reality: Interval): SVGElement {
  const L = LAYOUTS[kind];
  const x = (v: number) => L.left + (v / MAX) * (L.W - L.left - L.right);
  const svg = node("svg", { viewBox: `0 0 ${L.W} ${L.H}`, role: "img", "aria-labelledby": "chart-title chart-caption", class: `interval-chart ${kind}` });
  svg.append(node("title", { id: "chart-title" }, "Interval chart of the share of questions whose pick kept its listed position"));
  const zones: [number, number, string][] = [[0, 0.2, "content-driven"], [0.2, 0.5, "mixed"], [0.5, MAX, "position-dominated"]];
  zones.forEach(([a, b, label], i) => {
    svg.append(node("rect", { x: x(a), y: L.top, width: x(b) - x(a), height: L.bottom - L.top, class: i === 1 ? "zone zone-mid" : "zone" }));
    svg.append(node("text", { x: (x(a) + x(b)) / 2, y: L.top - 12, "text-anchor": "middle", class: "zone-label" }, label));
  });
  for (const t of [0, 0.2, 0.5]) {
    svg.append(node("line", { x1: x(t), x2: x(t), y1: L.top, y2: L.bottom, class: t === 0 ? "axis" : "rule" }));
    svg.append(node("text", { x: x(t), y: L.bottom + 22, "text-anchor": "middle", class: "tick" }, t === 0 ? "0" : t.toFixed(2)));
  }
  svg.append(node("line", { x1: x(0), x2: L.W - L.right, y1: L.bottom, y2: L.bottom, class: "axis" }));
  const rows: [Interval, string, boolean][] = [[primary, "Belief questions", true], [reality, "Reality question", false]];
  rows.forEach(([r, label, lead], i) => {
    const y = L.rows[i];
    if (kind === "wide") {
      svg.append(node("text", { x: 0, y: y + L.labelDy[0], class: "row-label" }, label));
      svg.append(node("text", { x: 0, y: y + L.labelDy[1], class: "row-sub" }, `${r.count} of ${r.n}`));
    } else {
      svg.append(node("text", { x: L.left + 6, y: y + L.labelDy[0], class: "row-label" }, `${label}, ${r.count} of ${r.n}`));
    }
    svg.append(node("line", { x1: x(r.ci95[0]), x2: x(r.ci95[1]), y1: y, y2: y, class: lead ? "ci ci-lead" : "ci" }));
    for (const end of r.ci95) {
      svg.append(node("line", { x1: x(end), x2: x(end), y1: y - 8, y2: y + 8, class: lead ? "ci ci-lead" : "ci" }));
      svg.append(node("text", { x: x(end), y: y + 26, "text-anchor": "middle", class: "end-label" }, fmt(end)));
    }
    svg.append(node("circle", { cx: x(r.estimate), cy: y, r: 6, class: lead ? "dot dot-lead" : "dot" }));
    svg.append(node("text", { x: x(r.estimate), y: y - 14, "text-anchor": "middle", class: lead ? "est est-lead" : "est" }, fmt(r.estimate)));
    if (r.decision) svg.append(node("text", { x: x(r.ci95[1]) + 12, y: y + 5, class: "decision" }, r.decision));
  });
  return svg;
}

/* One interval chart: the belief-question rate and the reality-question rate over the protocol's decision zones. */
export function renderChart(box: HTMLElement, primary: Interval, reality: Interval): void {
  let shown = "";
  const fit = () => {
    const kind = box.clientWidth > 0 && box.clientWidth < 480 ? "narrow" : "wide";
    if (kind === shown) return;
    shown = kind;
    box.replaceChildren(draw(kind, primary, reality));
  };
  fit();
  new ResizeObserver(fit).observe(box);
}
