import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, reducedMotion } from "./playback";
import { downloadJson } from "./export";

interface Claim { id: string; text: string; display_values: string[]; label: string; evidence: string[] }
interface Case { mailbox: string; diff_points: number; evidence: string }
interface Pooled { diff_points: number; ci95: [number, number]; emails: number; evidence: string }
interface Prefs { mailbox: string; compare: string }

const PREFS_KEY = "langevin-foldering-prefs";
const POOLED = "pooled";
const THESIS_URL = "https://spectrum.library.concordia.ca/978684/1/Amayri_PhD_F2014.pdf";
const ENRON_URL = "https://www.cs.cmu.edu/~enron/";
const UNSLOP_URL = "https://heydamir.design/unslop";

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;

const esc = (s: string): string => s.replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]!);
const fmt = (n: number): string => String(n);

function claimsOf(data: StudyData): Map<string, Claim> {
  return new Map((data.claims as Claim[]).map((c) => [c.id, c]));
}

function claimBlock(claims: Map<string, Claim>, id: string): string {
  const c = claims.get(id);
  if (!c) throw new Error(`claim ${id} missing`);
  return `<p class="claim" id="claim-${id}">${esc(c.text)}<span class="claim-meta">Claim ${id}, ${esc(c.label)}</span></p>`;
}

function relationTo(sel: Case, prefs: Prefs, cases: Case[], pooled: Pooled): { kind: "pooled" | "mailbox"; relation: string; reading: string; other?: Case } {
  if (prefs.compare === POOLED) {
    const [lo, hi] = pooled.ci95;
    const relation = sel.diff_points > hi ? "above" : sel.diff_points < lo ? "below" : "inside";
    const where = relation === "inside" ? "inside the pooled interval" : `${relation} the pooled interval`;
    return { kind: "pooled", relation, reading: `For ${sel.mailbox} the tuned linear SVM's lead sits ${where} of ${fmt(lo)} to ${fmt(hi)} points.` };
  }
  const other = cases.find((c) => c.mailbox === prefs.compare)!;
  const relation = sel.diff_points > other.diff_points ? "larger" : "smaller";
  return { kind: "mailbox", relation, other, reading: `The tuned linear SVM's lead is ${relation} for ${sel.mailbox} than for ${other.mailbox}.` };
}

function stripSvg(cases: Case[], pooled: Pooled, margin: number, prefs: Prefs): string {
  const W = 640, left = 116, right = 612, top = 36, row = 36;
  const rows = [...cases.map((c) => ({ name: c.mailbox, v: c.diff_points })), { name: "pooled", v: pooled.diff_points }];
  const H = top + rows.length * row + 36;
  const max = 14;
  const x = (v: number): number => left + (v / max) * (right - left);
  const ticks = [0, 2, 4, 6, 8, 10, 12, 14];
  const [lo, hi] = pooled.ci95;
  const bottom = top + rows.length * row;
  let s = `<svg class="strip" viewBox="0 0 ${W} ${H}" role="img" aria-labelledby="strip-title strip-desc">`;
  s += `<title id="strip-title">Tuned linear SVM minus Langevin mixture, in points, per mailbox and pooled</title>`;
  s += `<desc id="strip-desc">${esc(rows.map((r) => `${r.name} ${fmt(r.v)}`).join(", "))}; pooled interval ${fmt(lo)} to ${fmt(hi)}; margin ${fmt(margin)}.</desc>`;
  for (const t of ticks) s += `<line class="grid" x1="${x(t)}" x2="${x(t)}" y1="${top - 8}" y2="${bottom}"/><text x="${x(t)}" y="${bottom + 20}" text-anchor="middle" font-size="12">${t}</text>`;
  s += `<rect class="band" x="${x(lo)}" y="${top - 8}" width="${x(hi) - x(lo)}" height="${bottom - top + 8}" stroke-width="1"/>`;
  s += `<line class="zero" x1="${x(0)}" x2="${x(0)}" y1="${top - 8}" y2="${bottom}" stroke-width="1.5"/>`;
  s += `<line class="margin-line" x1="${x(margin)}" x2="${x(margin)}" y1="${top - 8}" y2="${bottom}" stroke-width="1.5"/>`;
  s += `<text x="${x(margin) + 4}" y="${top - 16}" font-size="12">margin</text>`;
  s += `<text x="${x(lo)}" y="${top - 16}" font-size="12">pooled CI</text>`;
  rows.forEach((r, i) => {
    const y = top + i * row + row / 2;
    const isSel = r.name === prefs.mailbox;
    const isCmp = r.name === prefs.compare;
    s += `<line class="axis" x1="${left}" x2="${right}" y1="${y}" y2="${y}" stroke-width="0.5"/>`;
    s += `<text class="${isSel ? "label-selected" : ""}" x="${left - 12}" y="${y + 4}" text-anchor="end" font-size="13">${esc(r.name)}</text>`;
    if (r.name === "pooled") s += `<rect class="pooled" x="${x(r.v) - 6}" y="${y - 6}" width="12" height="12"/>`;
    else s += `<circle class="dot${isSel ? " selected" : ""}" cx="${x(r.v)}" cy="${y}" r="${isSel ? 8 : 6}"/>`;
    if (isCmp) s += `<circle class="ring" cx="${x(r.v)}" cy="${y}" r="11"/>`;
    s += `<text class="value${isSel ? " label-selected" : ""}" x="${x(r.v) + 18}" y="${y + 4}" font-size="12">${fmt(r.v)}</text>`;
  });
  const percent = (value: number) => 100 * value / max;
  const mobile = rows.map((r) => {
    const selected = r.name === prefs.mailbox;
    const compared = r.name === prefs.compare;
    const marker = r.name === "pooled" ? "pooled" : selected ? "selected" : compared ? "compared" : "";
    const status = selected ? " · selected" : compared ? " · comparison" : "";
    return `<div class="phone-mailbox">
      <span>${esc(r.name)}${status}</span><strong>${fmt(r.v)}</strong>
      <div class="phone-mailbox-track" aria-hidden="true">
        <span class="phone-mailbox-band" style="left:${percent(lo)}%;width:${percent(hi-lo)}%"></span>
        <span class="phone-mailbox-margin" style="left:${percent(margin)}%"></span>
        <span class="phone-mailbox-dot ${marker}" style="left:${percent(r.v)}%"></span>
      </div>
    </div>`;
  }).join("");
  return s + `</svg><div class="phone-mailboxes">${mobile}
    <p>Scale: 0–${max} points. Shaded band: pooled 95% CI, ${fmt(lo)}–${fmt(hi)}. Dashed line: ${fmt(margin)}-point margin.</p></div>`;
}

function render(data: StudyData): void {
  const claims = claimsOf(data);
  const cases = data.cases as Case[];
  const pooled = data.pooled as Pooled;
  const margin = data.margin_points as number;
  const names = cases.map((c) => c.mailbox);
  const prefs = readPrefs<Prefs>(PREFS_KEY, { mailbox: names[0], compare: POOLED });
  if (!names.includes(prefs.mailbox)) prefs.mailbox = names[0];
  if (prefs.compare !== POOLED && (!names.includes(prefs.compare) || prefs.compare === prefs.mailbox)) prefs.compare = POOLED;
  const c6 = claims.get("C6")!;

  app.innerHTML = `
  <section class="hero" aria-labelledby="question">
    <div class="hero-question">
      <h1 id="question">Does a Langevin mixture file Enron email into folders more accurately than an SVM?</h1>
      <div class="folder">
        <h2 class="tab">Thesis setting, Table 2.5</h2>
        <div class="folder-body">
          <p class="lead">O. Amayri's 2014 Ph.D. thesis (Concordia University) treats each email as a direction on a sphere and classifies it with a Langevin mixture, a model built for directional data. Table 2.5 reports that classifier ahead of SVMs with polynomial, RBF and sigmoid kernels on the folders of 7 Enron users, and ahead of a Gaussian mixture on most of them.</p>
          <p><a class="action" href="#inspector">Inspect a mailbox</a></p>
        </div>
      </div>
    </div>
    <div class="folder">
      <h2 class="tab">Our rerun, libsvm default settings</h2>
      <div class="folder-body">
        <p class="figure">${esc(c6.display_values[0])} <small>points, Langevin mixture ahead</small></p>
        ${claimBlock(claims, "C6")}
        <h3>Saved example: where the default SVMs filed each email</h3>
        ${claimBlock(claims, "C7")}
      </div>
    </div>
  </section>

  <section class="section folder" aria-labelledby="paper">
    <h2 class="tab" id="paper">Thesis setting: what Section 2.4.2 set out to do</h2>
    <div class="folder-body">
      <p>The thesis asks whether a model made for directional data sorts email into folders better than the usual text classifiers. Each email becomes a vector of term weights scaled to length one, so only its direction matters. A Langevin distribution (also called von Mises-Fisher) describes directions gathered around a mean direction, and the thesis fits mixtures of them. We rebuilt the classifier as one mixture per folder, with a new email going to the folder whose model makes it most probable; the thesis does not spell this step out.</p>
      <p>Section 2.4.2 orders each user's email by date and tests in chronological rounds: train on the earlier emails, file the next batch, repeat. Table 2.5 reports each method's average accuracy and variance per user. No code or outputs were released with the thesis.</p>
      <details>
        <summary>Method in plain terms, as we rebuilt it</summary>
        <p>Text: subject line and body, lowercased words, English stop words removed, rare terms dropped, counts scaled to length one.</p>
        <p>Langevin mixture: one mixture per folder fitted by expectation maximisation, the number of components chosen by message length, then a Bayes rule with training folder frequencies as priors.</p>
        <p>Gaussian mixture: the thesis does not say how it fitted one to vectors with thousands of terms; ours reduces them with a truncated SVD first.</p>
        <p>SVMs: the thesis names libsvm and gives no settings, so the rerun uses libsvm's default cost and kernel settings through scikit-learn.</p>
      </details>
    </div>
  </section>

  <section class="section folder" aria-labelledby="rerun">
    <h2 class="tab" id="rerun">Our rerun: libsvm default settings, Enron release of May 7, 2015</h2>
    <div class="folder-body">
      ${claimBlock(claims, "C1")}
      <p>The ordering in Table 2.5 holds in this setting: the Langevin mixture is far ahead of the best default-setting SVM (claim C6, in the first folder above). The predictions show why: each default-setting SVM files every test email in the largest training folder, and the default RBF kernel values are nearly constant (claim C7).</p>
    </div>
  </section>

  <section class="section folder" aria-labelledby="close">
    <h2 class="tab" id="close">Thesis numbers against our pipeline: how close we came</h2>
    <div class="folder-body">
      ${claimBlock(claims, "C11")}
      ${claimBlock(claims, "C12")}
      <p>So our rerun reproduces the ordering of Table 2.5 but not its levels. Our tokenizer, our chronological protocol, our Gaussian mixture setup and the SVM settings all differ from what the thesis states or leaves open, and this run does not separate their effects.</p>
    </div>
  </section>

  <section class="section folder" aria-labelledby="extension">
    <h2 class="tab" id="extension">Our extension: linear SVM with C tuned on a chronological holdout</h2>
    <div class="folder-body">
      <p class="lead">Because the default SVMs filed every email in one folder, we asked a narrower question before sealing the protocol: does the Langevin mixture's lead survive a linear SVM whose cost C is chosen on a chronological holdout? The answer concerns SVM setup inside our pipeline. It says nothing about the numbers in the thesis.</p>
      ${claimBlock(claims, "C2")}
      ${claimBlock(claims, "C3")}
      ${claimBlock(claims, "C4")}
    </div>
  </section>

  <section class="section folder" aria-labelledby="secondary">
    <h2 class="tab" id="secondary">Same run, secondary comparisons: Gaussian mixture and RBF SVM with gamma 1</h2>
    <div class="folder-body">
      ${claimBlock(claims, "C8")}
    </div>
  </section>

  <section class="section folder" id="inspector" aria-labelledby="inspector-title" tabindex="-1">
    <h2 class="tab" id="inspector-title">Mailbox inspector: tuned linear SVM minus Langevin mixture, per mailbox</h2>
    <div class="folder-body">
      <p>Pick one of the 4 mailboxes in our cohort to read its difference and the file it comes from, compare it with the pooled result or another mailbox, and download the case record.</p>
      <div class="controls">
        <fieldset>
          <legend>Mailbox</legend>
          <div class="mailboxes">${names.map((m) => `<label><input type="radio" name="mailbox" value="${esc(m)}" data-mailbox="${esc(m)}">${esc(m)}</label>`).join("")}</div>
        </fieldset>
        <div>
          <label class="field-label" for="compare">Compare with</label>
          <select id="compare"></select>
        </div>
      </div>
      <div class="chart-wrap">
        <p class="chart-caption" id="strip-caption">Points by which the tuned linear SVM was more accurate than the Langevin mixture. Band: pooled 95 percent interval. Dashed line: the 2-point margin of the decision rule.</p>
        <div class="scroll-region" role="region" aria-labelledby="strip-caption" tabindex="0" id="strip"></div>
      </div>
      <div class="evidence">
        <dl class="pair-list">
          <dt>Mailbox</dt><dd id="case-name" class="mono"></dd>
          <dt>Tuned linear SVM minus Langevin mixture</dt><dd><span id="case-value"></span> points</dd>
          <dt>Compared with</dt><dd id="case-compare"></dd>
          <dt>Reading</dt><dd id="relation"></dd>
          <dt>Evidence</dt><dd><code id="case-evidence"></code></dd>
        </dl>
        ${claimBlock(claims, "C5")}
      </div>
      <div class="actions">
        <button id="export" type="button">Download case record</button>
        <button id="play" type="button" class="quiet">Play the 4 mailboxes</button>
        <span id="playstate" aria-live="polite"></span>
      </div>
      <p id="motion-note" class="claim-meta" hidden>Motion is reduced on this device, so the strip stays still; pick a mailbox above.</p>
    </div>
  </section>

  <section class="section folder" aria-labelledby="checks">
    <h2 class="tab" id="checks">Checks on our run: separate validator and clean rerun</h2>
    <div class="folder-body">
      ${claimBlock(claims, "C9")}
      ${claimBlock(claims, "C10")}
      <p>The validator's interval equals ours to the third decimal, so it probably used the same resampling stream. It confirms the procedure and is not an independent estimate. It does not refit the classifiers.</p>
    </div>
  </section>

  <section class="section" aria-labelledby="more">
    <h2 id="more">Limits, evidence and sources</h2>
    <details id="limits">
      <summary>Limits and what was not run</summary>
      ${claimBlock(claims, "C13")}
      <ul>
        <li>Test emails from folders not yet seen in training count as errors for every method.</li>
        <li>The interval resamples emails within each mailbox; clustering by chronological round is not modelled, so per-mailbox results are shown beside it.</li>
        <li>The question changed after a development run on one other mailbox and before the seal; that mailbox is left out of every number here.</li>
      </ul>
    </details>
    <details>
      <summary>Evidence behind each claim</summary>
      <ul class="evidence-list">${(data.claims as Claim[]).map((c) => `<li>Claim ${c.id}, ${esc(c.label)}: ${c.evidence.map((e) => `<code>${esc(e)}</code>`).join(", ")}</li>`).join("")}</ul>
      <p>Every claim, its label and its evidence files are listed in the study's CLAIMS.md and claims.json. This page loads data.json, which is built only from the validated run and checked field by field against claims.json.</p>
    </details>
    <details>
      <summary>Sources and licenses</summary>
      <ul>
        <li>Thesis: O. Amayri, "Statistical Analysis of Spherical Data: Clustering, Feature Selection and Applications", Ph.D. thesis, Concordia University, 2014. <a href="${THESIS_URL}">PDF at Concordia's Spectrum repository</a>. Copyright of its author; we link to it and do not copy it.</li>
        <li>Data: the Enron email dataset as distributed by CMU, release of May 7, 2015 (<a href="${ENRON_URL}">CMU Enron page</a>). It has no formal license; CMU distributes it as a resource for researchers and asks users to be sensitive to the privacy of the people involved. This page shows no message text.</li>
        <li>Design method: Unslop by Damir Sokolovsky, CC BY 4.0 (<a href="${UNSLOP_URL}">project page</a>).</li>
      </ul>
    </details>
  </section>`;

  const radios = [...app.querySelectorAll<HTMLInputElement>("input[name=mailbox]")];
  const compare = app.querySelector<HTMLSelectElement>("#compare")!;
  const strip = app.querySelector<HTMLElement>("#strip")!;
  const playBtn = app.querySelector<HTMLButtonElement>("#play")!;
  const playState = app.querySelector<HTMLElement>("#playstate")!;

  function fillCompare(): void {
    compare.innerHTML = `<option value="${POOLED}">Pooled result, all 4 mailboxes</option>` +
      names.filter((m) => m !== prefs.mailbox).map((m) => `<option value="${esc(m)}">${esc(m)}</option>`).join("");
    compare.value = prefs.compare;
  }

  function update(): void {
    const sel = cases.find((c) => c.mailbox === prefs.mailbox)!;
    const rel = relationTo(sel, prefs, cases, pooled);
    radios.forEach((r) => { r.checked = r.value === prefs.mailbox; });
    fillCompare();
    strip.innerHTML = stripSvg(cases, pooled, margin, prefs);
    app.querySelector("#case-name")!.textContent = sel.mailbox;
    app.querySelector("#case-value")!.textContent = fmt(sel.diff_points);
    app.querySelector("#case-compare")!.textContent = rel.kind === POOLED
      ? `Pooled over ${pooled.emails.toLocaleString("en-US")} test emails: ${fmt(pooled.diff_points)} points, interval ${fmt(pooled.ci95[0])} to ${fmt(pooled.ci95[1])}`
      : `${rel.other!.mailbox}: ${fmt(rel.other!.diff_points)} points`;
    app.querySelector("#relation")!.textContent = rel.reading;
    app.querySelector("#case-evidence")!.textContent = sel.evidence;
  }

  radios.forEach((r) => r.addEventListener("change", () => {
    prefs.mailbox = r.value;
    if (prefs.compare === prefs.mailbox) prefs.compare = POOLED;
    writePrefs(PREFS_KEY, prefs);
    update();
  }));
  compare.addEventListener("change", () => {
    prefs.compare = compare.value;
    writePrefs(PREFS_KEY, prefs);
    update();
  });

  let finished = true;
  const playback = new Playback(cases.length, 1600, (i) => {
    prefs.mailbox = cases[i].mailbox;
    if (prefs.compare === prefs.mailbox) prefs.compare = POOLED;
    update();
  }, (s) => {
    finished = s === "done";
    playState.textContent = s === "playing" ? "Playing" : s === "paused" ? "Paused" : "Done";
    playBtn.textContent = s === "playing" ? "Pause" : "Play the 4 mailboxes";
  });
  playBtn.addEventListener("click", () => {
    if (playBtn.textContent === "Pause") { playback.pause(); return; }
    if (finished) playback.jump(0);
    finished = false;
    playback.play();
  });
  if (reducedMotion.matches) {
    playBtn.hidden = true;
    app.querySelector<HTMLElement>("#motion-note")!.hidden = false;
  }

  app.querySelector("#export")!.addEventListener("click", () => {
    const sel = cases.find((c) => c.mailbox === prefs.mailbox)!;
    const rel = relationTo(sel, prefs, cases, pooled);
    const comparePayload = rel.kind === POOLED
      ? { kind: "pooled", diff_points: pooled.diff_points, ci95: pooled.ci95, emails: pooled.emails, evidence: pooled.evidence }
      : { kind: "mailbox", mailbox: rel.other!.mailbox, diff_points: rel.other!.diff_points, evidence: rel.other!.evidence };
    downloadJson(`langevin-foldering-case-${sel.mailbox}.json`, {
      record: "mailbox case record",
      methods: data.methods,
      case: sel,
      compare: comparePayload,
      relation: rel.relation,
      reading: rel.reading,
    }, data, rel.kind === POOLED ? ["C5", "C2"] : ["C5"]);
  });

  update();
}

const retry = document.querySelector<HTMLButtonElement>("#retry")!;

async function start(retrying = false): Promise<void> {
  if (retrying) retry.setAttribute("aria-disabled", "true");
  status.classList.remove("done");
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  if (!retrying) errorBox.hidden = true;
  try {
    const data = await loadData();
    if (!Array.isArray(data.cases) || typeof data.pooled !== "object") throw new Error("unexpected data shape");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Data loaded";
    status.classList.add("done");
    // A keyboard retry should resume at the study, unless the reader moved focus.
    const focusResults = document.activeElement === retry;
    errorBox.hidden = true;
    if (focusResults) {
      const heading = [...document.querySelectorAll<HTMLElement>("h1")].find((item) => item.getClientRects().length > 0)!;
      heading.tabIndex = -1;
      heading.focus();
    }
  } catch {
    app.hidden = true;
    app.removeAttribute("data-ready");
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  } finally {
    retry.removeAttribute("aria-disabled");
  }
}

retry.addEventListener("click", () => {
  if (retry.getAttribute("aria-disabled") !== "true") void start(true);
});
void start();
