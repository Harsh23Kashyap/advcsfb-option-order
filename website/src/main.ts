import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";
import { renderChart } from "./chart";

type Row = [gold: number, lpFirst: number, lpSecond: number, chosen: number];
interface Case {
  story: string; task: string; category: string; category_key: string; idx: number; cluster: string;
  questions: Record<string, { A: Row; B: Row }>;
}
interface SwapData extends StudyData {
  model: string;
  sources: { rows: string; rows_sha256: string; analysis: string };
  primary: { count: number; n: number; estimate: number; ci95: [number, number]; decision: string; n_clusters: number };
  reality: { count: number; n: number; estimate: number; ci95: [number, number] };
  cases: Case[];
}

const PREFS_KEY = "swap-ladder-prefs";
const SAVED_EXAMPLE = "unexpected_transfer:fb:3";
const TASK_NAMES: Record<string, string> = { unexpected_transfer: "Unexpected transfer", unexpected_contents: "Unexpected contents" };
const QUESTION_NAMES: Record<string, string> = { "1": "Reality question", "2": "First belief question", "3": "Second belief question" };
const SLOT_NAMES = ["first listed", "second listed"];

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;

function el<K extends keyof HTMLElementTagNameMap>(tag: K, cls?: string, text?: string): HTMLElementTagNameMap[K] {
  const node = document.createElement(tag);
  if (cls) node.className = cls;
  if (text !== undefined) node.textContent = text;
  return node;
}

const kept = (q: { A: Row; B: Row }) => q.A[3] === q.B[3];

/* The option listed first in the released prompt is drawn as a ring; order B puts it in the second slot. */
function slotContent(order: "A" | "B", slot: number): "ring" | "square" {
  const released = order === "A" ? slot : 1 - slot;
  return released === 0 ? "ring" : "square";
}

function column(order: "A" | "B", row: Row): HTMLElement {
  const col = el("div", `col col-${order.toLowerCase()}`);
  for (const slot of [0, 1]) {
    const box = el("div", "slot");
    const glyph = el("span", `glyph ${slotContent(order, slot)}`);
    glyph.setAttribute("aria-hidden", "true");
    box.append(glyph, el("span", "slot-name", SLOT_NAMES[slot]));
    if (row[3] === slot) { box.classList.add("picked"); box.append(el("span", "tag tag-pick", "picked")); }
    if (row[0] === slot) box.append(el("span", "tag tag-key", "answer key"));
    col.append(box);
  }
  return col;
}

function describe(q: { A: Row; B: Row }): string {
  const a = SLOT_NAMES[q.A[3]], b = SLOT_NAMES[q.B[3]];
  const ok = (r: Row) => (r[3] === r[0] ? "matching the answer key" : "not the answer key");
  return `Released order: picked the ${a} option, ${ok(q.A)}. Swapped order: picked the ${b} option, ${ok(q.B)}. ` +
    (kept(q) ? "The pick kept its listed position." : "The pick moved with the content.");
}

function ladder(name: string, q: { A: Row; B: Row }): HTMLElement {
  const fig = el("figure", "ladder");
  fig.dataset.kept = String(kept(q));
  fig.dataset.step = "3";
  fig.setAttribute("aria-label", `${name}. ${describe(q)}`);
  fig.append(el("p", "q-name", name));
  const head = el("div", "ladder-head");
  head.setAttribute("aria-hidden", "true");
  head.append(el("span", "", "Released order"), el("span"), el("span", "", "Swapped order"));
  const body = el("div", "ladder-body");
  const ys = [25, 75];
  const rung = document.createElementNS("http://www.w3.org/2000/svg", "svg");
  rung.setAttribute("class", "rung");
  rung.setAttribute("viewBox", "0 0 100 100");
  rung.setAttribute("preserveAspectRatio", "none");
  rung.setAttribute("aria-hidden", "true");
  const line = document.createElementNS("http://www.w3.org/2000/svg", "line");
  line.setAttribute("x1", "0"); line.setAttribute("x2", "100");
  line.setAttribute("y1", String(ys[q.A[3]])); line.setAttribute("y2", String(ys[q.B[3]]));
  line.setAttribute("vector-effect", "non-scaling-stroke");
  rung.append(line);
  body.append(column("A", q.A), rung, column("B", q.B));
  const verdict = el("p", "verdict-line", kept(q) ? "Straight: kept its position" : "Crossed: moved with the content");
  fig.append(head, body, verdict);
  return fig;
}

function beliefSummary(c: Case): string {
  const k = ["2", "3"].filter((q) => kept(c.questions[q])).length;
  return k === 2 ? "Both belief questions kept their listed position" : k === 1 ? "One belief question kept its listed position, the other moved with the content" : "Both belief questions moved with the content";
}

function renderSaved(data: SwapData): void {
  const c = data.cases.find((x) => x.story === SAVED_EXAMPLE) ?? data.cases[0];
  const box = document.querySelector<HTMLElement>("#saved-ladders")!;
  const first = ladder(QUESTION_NAMES["2"], c.questions["2"]);
  first.classList.add("narrow-hide");
  box.replaceChildren(first, ladder(QUESTION_NAMES["3"], c.questions["3"]));
  document.querySelector("#saved-caption")!.textContent =
    `Saved case ${c.story}, ${c.category} version, from the results file.`;
}

function renderClaims(data: SwapData): void {
  const list = document.querySelector<HTMLElement>("#claims")!;
  list.replaceChildren(...data.claims.map((c) => {
    const li = el("li");
    li.append(el("span", "claim-id", c.id), document.createTextNode(c.text), el("span", "claim-label", `Evidence label: ${(c as { label?: string }).label ?? "not given"}`));
    return li;
  }));
}

function renderInspector(data: SwapData): void {
  const task = document.querySelector<HTMLSelectElement>("#task")!;
  const category = document.querySelector<HTMLSelectElement>("#category")!;
  const story = document.querySelector<HTMLSelectElement>("#story")!;
  const title = document.querySelector<HTMLElement>("#case-title")!;
  const verdict = document.querySelector<HTMLElement>("#verdict")!;
  const ladders = document.querySelector<HTMLElement>("#case-ladders")!;
  const playBtn = document.querySelector<HTMLButtonElement>("#play")!;
  const pauseBtn = document.querySelector<HTMLButtonElement>("#pause")!;
  const resetBtn = document.querySelector<HTMLButtonElement>("#reset")!;
  const playState = document.querySelector<HTMLElement>("#playstate")!;
  const tasks = [...new Set(data.cases.map((c) => c.task))];
  const fill = (select: HTMLSelectElement, values: string[], label: (v: string) => string) =>
    select.replaceChildren(...values.map((v) => { const o = el("option", "", label(v)); o.value = v; return o; }));

  let current: Case = data.cases[0];
  const idleText = () => (reducedMotion.matches ? "showing all steps (reduced motion)" : "showing all steps");
  const setCategories = () => fill(category, [...new Set(data.cases.filter((c) => c.task === task.value).map((c) => c.category))], (v) => v);
  const setStories = () => fill(story, data.cases.filter((c) => c.task === task.value && c.category === category.value).map((c) => c.story), (v) => v);

  const steps = new Playback(4, 900, (i) => ladders.querySelectorAll<HTMLElement>(".ladder").forEach((l) => (l.dataset.step = String(i))), (s) => {
    playState.textContent = s === "playing" ? "playing" : s === "paused" ? "paused" : idleText();
    playBtn.disabled = s === "playing";
  });

  const show = () => {
    current = data.cases.find((c) => c.story === story.value) ?? data.cases[0];
    title.textContent = current.story;
    verdict.textContent = `${beliefSummary(current)}.`;
    ladders.replaceChildren(...["1", "2", "3"].map((q) => {
      const l = ladder(QUESTION_NAMES[q], current.questions[q]);
      if (q === "1") l.classList.add("wide-only");
      return l;
    }));
    steps.jump(3);
    playState.textContent = idleText();
    playBtn.disabled = false;
    writePrefs(PREFS_KEY, { story: current.story });
  };

  fill(task, tasks, (v) => TASK_NAMES[v] ?? v);
  const saved = readPrefs<{ story: string }>(PREFS_KEY, { story: data.cases[0].story });
  const start = data.cases.find((c) => c.story === saved.story) ?? data.cases[0];
  task.value = start.task; setCategories(); category.value = start.category; setStories(); story.value = start.story;
  show();

  task.addEventListener("change", () => { setCategories(); setStories(); show(); });
  category.addEventListener("change", () => { setStories(); show(); });
  story.addEventListener("change", show);
  playBtn.addEventListener("click", () => { steps.jump(0); steps.play(); });
  pauseBtn.addEventListener("click", () => steps.pause());
  resetBtn.addEventListener("click", () => { steps.reset(); steps.jump(3); playState.textContent = idleText(); });
  const motion = () => { playBtn.hidden = reducedMotion.matches; pauseBtn.hidden = reducedMotion.matches; resetBtn.hidden = reducedMotion.matches;
    playState.textContent = idleText(); };
  reducedMotion.addEventListener("change", motion);
  motion();

  document.querySelector("#export")!.addEventListener("click", () => {
    const questions = ["1", "2", "3"].map((q) => {
      const { A, B } = current.questions[q];
      const order = (r: Row) => ({ gold_position: r[0], logprob_first: r[1], logprob_second: r[2], chosen_position: r[3] });
      return { question: Number(q), role: QUESTION_NAMES[q], A: order(A), B: order(B), kept_listed_position: kept({ A, B }) };
    });
    downloadJson(`swap-case-${current.story.replace(/[^a-z0-9]+/gi, "-")}.json`, {
      kind: "swap ladder case", model: data.model, source_rows: data.sources.rows, rows_sha256: data.sources.rows_sha256,
      case: { story: current.story, task: current.task, category: current.category, cluster: current.cluster, questions },
    }, data, ["C2", "C3"]);
  });
}

function render(data: SwapData): void {
  renderSaved(data);
  renderChart(document.querySelector<HTMLElement>("#chart")!, data.primary, data.reality);
  renderInspector(data);
  renderClaims(data);
}

function isSwapData(d: StudyData): d is SwapData {
  const x = d as Partial<SwapData>;
  return Array.isArray(x.cases) && x.cases.length > 0 && !!x.primary && !!x.reality && !!x.sources;
}

async function start(): Promise<void> {
  status.hidden = false;
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const data = await loadData();
    if (!isSwapData(data)) throw new Error("unexpected data shape");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
    status.hidden = true;
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
