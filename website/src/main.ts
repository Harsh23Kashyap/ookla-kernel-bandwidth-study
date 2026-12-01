import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, reducedMotion } from "./playback";
import { downloadJson } from "./export";

type Method = { MSE: number; MAE: number; MNE: number; n: number; k?: number; param?: number };
type Region = { n_test: number; GP?: Method; FBKR: Method; STBKR: Method; L: number; stbkr_lower_tiles: number };
type Arm = { source: string; n_train: number; n_test: number; sparse: Region; dense: Region };
type Split = { seed: number; primary: Arm; mechanism: Arm };
type Interval = { mean: number; ci95: [number, number]; n: number; n_negative: number };
type Summary = { primary: Interval & { paper_value: number; verdict: string }; mechanism: Interval };
type ArmName = "primary" | "mechanism";
type RegionName = "sparse" | "dense";

const PREFS_KEY = "study-022-bench";
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const $ = <T extends HTMLElement>(sel: string) => document.querySelector<T>(sel)!;

const fmt = (x: number, d = 3) => (x < 0 ? "-" : "") + Math.abs(x).toFixed(d);
const signed = (x: number, d = 3) => (x > 0 ? "+" : "") + fmt(x, d);
const armLabel = (a: ArmName) => (a === "primary" ? "k = 5 arm" : "k = 50 arm");

let started = false;

function render(data: StudyData): void {
  const splits = data.splits as Split[];
  const summary = data.summary as Summary;
  const prefs = readPrefs(PREFS_KEY, { seed: splits[0].seed, compare: splits[1].seed, arm: "primary" as ArmName, region: "sparse" as RegionName });
  const seeds = splits.map((s) => s.seed);
  const state = {
    seed: seeds.includes(prefs.seed) ? prefs.seed : seeds[0],
    compare: seeds.includes(prefs.compare) ? prefs.compare : seeds[1],
    arm: prefs.arm === "mechanism" ? "mechanism" : "primary" as ArmName,
    region: prefs.region === "dense" ? "dense" : "sparse" as RegionName,
  };
  const bySeed = (seed: number) => splits.find((s) => s.seed === seed)!;

  renderSaved(splits[0]);
  renderGp(splits[0]);
  renderClaims(data);

  const list = $<HTMLUListElement>("#split-list");
  list.replaceChildren(...splits.map((s) => {
    const li = document.createElement("li");
    const b = document.createElement("button");
    b.type = "button";
    b.dataset.seed = String(s.seed);
    b.innerHTML = `<span class="mono">Split ${s.seed}</span><span class="mono small">L ${signed(s.primary.sparse.L)}</span>`;
    b.addEventListener("click", () => { state.seed = s.seed; update(); });
    li.append(b);
    return li;
  }));

  const pick = $<HTMLSelectElement>("#compare-pick");
  pick.replaceChildren(...splits.map((s) => new Option(`Split ${s.seed}`, String(s.seed))));
  pick.addEventListener("change", () => { state.compare = Number(pick.value); update(); });

  document.querySelectorAll<HTMLButtonElement>("[data-arm]").forEach((b) =>
    b.addEventListener("click", () => { state.arm = b.dataset.arm as ArmName; update(); }));
  document.querySelectorAll<HTMLButtonElement>("[data-region]").forEach((b) =>
    b.addEventListener("click", () => { state.region = b.dataset.region as RegionName; update(); }));

  function update(): void {
    writePrefs(PREFS_KEY, state);
    list.querySelectorAll<HTMLButtonElement>("button").forEach((b) => {
      if (Number(b.dataset.seed) === state.seed) b.setAttribute("aria-current", "true"); else b.removeAttribute("aria-current");
    });
    document.querySelectorAll<HTMLButtonElement>("[data-arm]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.arm === state.arm)));
    document.querySelectorAll<HTMLButtonElement>("[data-region]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.region === state.region)));
    pick.value = String(state.compare);
    renderEvidence(bySeed(state.seed), state.arm, state.region);
    renderCompare(bySeed(state.seed), bySeed(state.compare), state.arm, state.region);
    renderChart(splits, summary, state.seed);
  }

  $("#export").addEventListener("click", () => {
    const a = bySeed(state.seed), b = bySeed(state.compare);
    const row = (s: Split) => {
      const r = s[state.arm][state.region];
      return { seed: s.seed, source: s[state.arm].source, n_test: r.n_test, FBKR_MSE: r.FBKR.MSE, STBKR_MSE: r.STBKR.MSE, L: r.L };
    };
    const claimIds = state.arm === "primary" ? ["C1", "C3"] : ["C5"];
    downloadJson(`split-${a.seed}-vs-${b.seed}-${state.arm}-${state.region}.json`,
      { arm: state.arm, region: state.region, splits: [row(a), row(b)], L_difference: row(a).L - row(b).L }, data, claimIds);
  });

  const play = $<HTMLButtonElement>("#play");
  const playState = $<HTMLElement>("#playstate");
  const playback = new Playback(seeds.length, 700, (i) => { state.seed = seeds[i]; update(); }, (s) => { playState.textContent = s; });
  const syncMotion = () => { play.hidden = reducedMotion.matches; $<HTMLButtonElement>("#pause").hidden = reducedMotion.matches; };
  syncMotion();
  reducedMotion.addEventListener("change", syncMotion);
  play.addEventListener("click", () => { playback.reset(); playback.play(); });
  $("#pause").addEventListener("click", () => playback.pause());

  update();
}

function renderSaved(s: Split): void {
  const r = s.primary.sparse;
  $("#saved-case").innerHTML = `
    <p class="saved-seed mono">Split ${s.seed}</p>
    <dl class="pair-list">
      <dt>Training tiles</dt><dd class="mono">${s.primary.n_train.toLocaleString("en-US")}</dd>
      <dt>Sparse test tiles</dt><dd class="mono">${r.n_test}</dd>
      <dt>FBKR MSE</dt><dd class="mono">${r.FBKR.MSE.toFixed(1)}</dd>
      <dt>STBKR MSE</dt><dd class="mono">${r.STBKR.MSE.toFixed(1)}</dd>
      <dt>Log MSE ratio</dt><dd class="mono">${signed(r.L)}</dd>
    </dl>
    <p class="tally">STBKR had the smaller squared error on <strong>${r.stbkr_lower_tiles} of ${r.n_test}</strong> sparse test tiles in this split. It is one of the 8 of 16 splits where the ratio fell below 0; the other 8 went the other way.</p>`;
}

function renderGp(s: Split): void {
  const row = (name: string, r: Region) => `<tr><th scope="row">${name}</th><td>${r.n_test}</td><td>${r.GP!.MSE.toFixed(1)}</td><td>${r.FBKR.MSE.toFixed(1)}</td></tr>`;
  $("#gp-case").innerHTML = `
    <p class="saved-seed mono">Split ${s.seed}</p>
    <div class="scroll-region" tabindex="0" role="region" aria-label="GP control for split ${s.seed}">
      <table class="mono-table">
        <thead><tr><th scope="col">Region</th><th scope="col">Test tiles</th><th scope="col">GP MSE</th><th scope="col">FBKR MSE</th></tr></thead>
        <tbody>${row("Sparse", s.primary.sparse)}${row("Dense", s.primary.dense)}</tbody>
      </table>
    </div>
    <p class="tally">GP error is above the fixed bandwidth in both regions here, as in all 16 splits. Errors are in download Mbps, squared.</p>`;
}

function renderEvidence(s: Split, arm: ArmName, region: RegionName): void {
  const r = s[arm][region];
  const rows = (["GP", "FBKR", "STBKR"] as const).filter((m) => r[m]).map((m) => {
    const x = r[m]!;
    const setting = x.k === undefined ? "trained on a downsample" : `k = ${x.k}, ${m === "FBKR" ? "h" : "c"} = ${x.param}`;
    return `<tr><th scope="row">${m}</th><td>${x.MSE.toFixed(1)}</td><td>${x.MAE.toFixed(2)}</td><td>${x.MNE.toFixed(1)}</td><td>${setting}</td></tr>`;
  }).join("");
  $("#evidence").innerHTML = `
    <p class="evidence-head">Split <span class="mono">${s.seed}</span>, ${region} tiles, ${armLabel(arm)}: ${r.n_test} test tiles</p>
    <div class="scroll-region" tabindex="0" role="region" aria-label="Error table for split ${s.seed}">
      <table class="mono-table">
        <thead><tr><th scope="col">Method</th><th scope="col">MSE</th><th scope="col">MAE</th><th scope="col">Max error</th><th scope="col">Chosen setting</th></tr></thead>
        <tbody>${rows}</tbody>
      </table>
    </div>
    <p>Log MSE ratio, STBKR over FBKR: <strong class="mono">${signed(r.L)}</strong>. STBKR had the smaller squared error on ${r.stbkr_lower_tiles} of ${r.n_test} tiles. Errors are in download Mbps (squared for MSE).</p>`;
}

function renderCompare(a: Split, b: Split, arm: ArmName, region: RegionName): void {
  const la = a[arm][region].L, lb = b[arm][region].L;
  $("#compare-out").innerHTML = a.seed === b.seed
    ? `<p>Pick a different split to compare.</p>`
    : `<p>Split <span class="mono">${a.seed}</span>: <span class="mono">${signed(la)}</span>. Split <span class="mono">${b.seed}</span>: <span class="mono">${signed(lb)}</span>. Difference <span class="mono">${signed(la - lb)}</span> on the same tiles with a different random hold-out.</p>`;
}

function renderChart(splits: Split[], summary: Summary, selected: number): void {
  const W = 720, H = 210, padL = 112, padR = 24, lo = -0.4, hi = 1.5;
  const x = (v: number) => padL + ((v - lo) / (hi - lo)) * (W - padL - padR);
  const rowY = { primary: 70, mechanism: 140 };
  const ticks = [-0.25, 0, 0.5, 1, 1.5];
  const dots = (arm: ArmName) => splits.map((s) => {
    const v = s[arm].sparse.L, sel = s.seed === selected;
    return `<circle cx="${x(v).toFixed(1)}" cy="${rowY[arm]}" r="${sel ? 7 : 5}" class="dot ${arm}${sel ? " sel" : ""}"><title>Split ${s.seed}, ${armLabel(arm)}: ${signed(v)}</title></circle>`;
  }).join("");
  const ci = (arm: ArmName) => {
    const c = summary[arm].ci95;
    return `<line x1="${x(c[0])}" x2="${x(c[1])}" y1="${rowY[arm] + 18}" y2="${rowY[arm] + 18}" class="ci"/>`;
  };
  const paper = summary.primary.paper_value;
  $("#chart").innerHTML = `
  <svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Dot chart of log MSE ratio for 16 splits in each arm. The k = 5 arm sits around 0, the k = 50 arm around 1.1, and the paper's value is left of both.">
    ${ticks.map((t) => `<line x1="${x(t)}" x2="${x(t)}" y1="30" y2="${H - 30}" class="grid${t === 0 ? " zero" : ""}"/><text x="${x(t)}" y="${H - 10}" class="tick">${t === 0 ? "0" : signed(t, 2)}</text>`).join("")}
    <line x1="${x(paper)}" x2="${x(paper)}" y1="24" y2="${H - 30}" class="paper"/>
    <text x="${x(paper) - 6}" y="20" class="paper-label" text-anchor="end">paper</text>
    <text x="8" y="${rowY.primary + 5}" class="row-label">k = 5</text>
    <text x="8" y="${rowY.mechanism + 5}" class="row-label">k = 50</text>
    ${ci("primary")}${ci("mechanism")}${dots("primary")}${dots("mechanism")}
  </svg>`;
  $("#chart-table").innerHTML = `<caption>Log MSE ratio per split, New Mexico sparse tiles</caption>
    <thead><tr><th scope="col">Split</th><th scope="col">k = 5 arm</th><th scope="col">k = 50 arm</th></tr></thead>
    <tbody>${splits.map((s) => `<tr><th scope="row" class="mono">${s.seed}</th><td class="mono">${signed(s.primary.sparse.L)}</td><td class="mono">${signed(s.mechanism.sparse.L)}</td></tr>`).join("")}</tbody>`;
}

function renderClaims(data: StudyData): void {
  $("#claims-list").innerHTML = data.claims.map((c) => `<li><span class="mono">${c.id}</span> ${c.text}</li>`).join("");
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const data = await loadData();
    if (!Array.isArray(data.splits) || !data.summary) throw new Error("unexpected data shape");
    if (!started) { render(data); started = true; }
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
