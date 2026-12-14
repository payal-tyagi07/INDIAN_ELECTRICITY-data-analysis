/* India Grid Intelligence: dashboard logic. Each page renders once, on first visit. */
const C = { forest: "#0f4d2a", forest2: "#17623a", leaf: "#2f9e5b", mint: "#cfe9d7", lime: "#8fd14f", teal: "#0f766e", olive: "#6b7f3a", amber: "#d99a1e", muted: "#5a6e60", line: "#e3ece6" };
const PAL = [C.forest, C.leaf, C.lime, C.teal, C.amber, C.olive, "#7fb8a0"];
const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
const DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];
const HOURS = [...Array(24).keys()];
const $ = (id) => document.getElementById(id);
const fmt = (n, d = 0) => Number(n).toLocaleString("en-IN", { maximumFractionDigits: d, minimumFractionDigits: d });
const cache = {};
const load = async (n) => (cache[n] ??= await (await fetch(`data/${n}.json`)).json());

Chart.defaults.font.family = '"Public Sans", system-ui, sans-serif';
Chart.defaults.color = C.muted;
Chart.defaults.maintainAspectRatio = false;
Chart.defaults.plugins.legend.position = "bottom";
Chart.defaults.plugins.legend.labels.boxWidth = 12;
Chart.defaults.elements.line.borderWidth = 2;
Chart.defaults.elements.point.radius = 0;
Chart.defaults.elements.point.hoverRadius = 4;
Chart.defaults.interaction = { mode: "index", intersect: false };

const charts = {};
function mk(id, type, data, options = {}) {
  charts[id]?.destroy();
  const base = { scales: { x: { grid: { display: false } }, y: { grid: { color: C.line } } } };
  charts[id] = new Chart($(id), { type, data, options: merge(base, options) });
  return charts[id];
}
function merge(a, b) {
  for (const k in b) a[k] = b[k] && typeof b[k] === "object" && !Array.isArray(b[k]) ? merge(a[k] || {}, b[k]) : b[k];
  return a;
}
const mg = (...o) => o.reduce((acc, x) => merge(acc, x), {});
const axisTitle = (x, y) => ({ scales: { x: { title: { display: !!x, text: x } }, y: { title: { display: !!y, text: y } } } });
const dateTicks = { scales: { x: { ticks: { maxTicksLimit: 8, maxRotation: 0, callback(v) { return this.getLabelForValue(v).slice(0, 4); } } } } };
const kpis = (id, items) => ($(id).innerHTML = items.map(([v, l, hl]) => `<div class="kpi ${hl ? "hl" : ""}"><b>${v}</b><span>${l}</span></div>`).join(""));
const table = (id, head, rows, bestIdx = -1) => ($(id).innerHTML = `<thead><tr>${head.map((h) => `<th>${h}</th>`).join("")}</tr></thead><tbody>${rows.map((r, i) => `<tr class="${i === bestIdx ? "best" : ""}">${r.map((c) => `<td>${c}</td>`).join("")}</tr>`).join("")}</tbody>`);

function mix(t, a = [243, 248, 244], b = [15, 77, 42]) { return a.map((v, i) => Math.round(v + (b[i] - v) * t)); }
function heat(id, rows, rowLabels, colLabels, { min, max, fmtFn = (v) => v.toFixed(0), diverge = false }) {
  const body = rows.map((r, i) => `<tr><th>${rowLabels[i]}</th>${r.map((v) => {
    let rgb, t;
    if (diverge) { t = Math.abs(v); rgb = mix(t, [255, 255, 255], v >= 0 ? [15, 77, 42] : [217, 154, 30]); }
    else { t = (v - min) / (max - min); rgb = mix(t); }
    return `<td style="background:rgb(${rgb});color:${t > 0.55 ? "#fff" : "#10281a"}">${fmtFn(v)}</td>`;
  }).join("")}</tr>`).join("");
  $(id).innerHTML = `<table><thead><tr><th></th>${colLabels.map((c) => `<th>${c}</th>`).join("")}</tr></thead><tbody>${body}</tbody></table>`;
}

const pages = {
  async overview() {
    const [o, d] = await Promise.all([load("overview"), load("demand")]);
    $("ov-lede").textContent = `National demand has grown about ${o.cagr_pct}% a year. This dashboard follows it through ${fmt(o.total_rows)} grid records, from daily reports to 15-minute SCADA readings.`;
    kpis("ov-kpis", [[`${o.mean_gw} GW`, "Mean hourly national demand"], [`${o.peak_gw} GW`, "Highest hourly demand"], [`${o.cagr_pct}%`, "Yearly growth, 2019 to 2023"],
      [`${o.best_mape}%`, `Day-ahead forecast error (naive baseline ${o.naive_mape}%)`, true]]);
    mk("c-daily", "line", { labels: d.daily.dates, datasets: [{ label: "Daily mean", data: d.daily.gw, borderColor: C.mint, borderWidth: 1 }, { label: "7-day average", data: d.daily.gw7, borderColor: C.forest }] }, mg(dateTicks, axisTitle("", "GW")));
    table("ov-files", ["File", "Rows", "Columns"], o.files.map((f) => [f.file + ".csv", fmt(f.rows), f.cols]));
  },

  async demand() {
    const d = await load("demand");
    $("dm-lede").textContent = `Demand peaks around ${d.peak_hour}:00 and bottoms out around ${d.trough_hour}:00. Summer hours are more likely to be extreme, and weekends are quieter than weekdays.`;
    heat("heat-hm", d.heatmap.gw, MONTHS, HOURS, { min: Math.min(...d.heatmap.gw.flat()), max: Math.max(...d.heatmap.gw.flat()), fmtFn: (v) => Math.round(v) });
    mk("c-dow", "line", { labels: HOURS, datasets: d.weekday_curves.map((c, i) => ({ label: DAYS[i], data: c, borderColor: i > 4 ? C.amber : PAL[i % 4], borderDash: i > 4 ? [5, 4] : [] })) }, axisTitle("Hour", "GW"));
    const base = d.probabilities["P(High)"];
    mk("c-hourprob", "bar", { labels: HOURS, datasets: [{ label: "P(high | hour)", data: d.hour_prob, backgroundColor: d.hour_prob.map((v) => (v > base ? C.forest2 : C.mint)) },
      { type: "line", label: "Overall 10%", data: HOURS.map(() => base), borderColor: C.amber, borderDash: [6, 4] }] }, axisTitle("Hour", "Probability"));
    table("dm-prob", ["Event", "Probability"], Object.entries(d.probabilities).map(([k, v]) => [k, (v * 100).toFixed(1) + "%"]));
    const y = d.yearly_ci;
    mk("c-ci", "line", { labels: y.map((r) => r.year), datasets: [{ label: "Upper", data: y.map((r) => r.hi), borderColor: "transparent", backgroundColor: "rgba(47,158,91,.2)", fill: "+1" },
      { label: "Lower", data: y.map((r) => r.lo), borderColor: "transparent" }, { label: "Mean", data: y.map((r) => r.mean), borderColor: C.forest, pointRadius: 4, pointBackgroundColor: C.forest }] }, axisTitle("", "GW"));
    mk("c-hist", "bar", { labels: d.hist.edges, datasets: [{ label: "Hours", data: d.hist.counts, backgroundColor: C.leaf, barPercentage: 1, categoryPercentage: 1 }] }, mg({ plugins: { legend: { display: false } }, scales: { x: { ticks: { maxTicksLimit: 8 } } } }, axisTitle("GW", "Hours")));
  },

  async regions() {
    const [d, s] = await Promise.all([load("demand"), load("states")]);
    const sh = s.shortage_share, worst = Object.keys(sh).sort((a, b) => sh[b] - sh[a])[0];
    $("rg-lede").textContent = `${s.top15.names[0]} uses the most energy per day. ${worst} reports shortages most often, on ${sh[worst]}% of state-days. The Southern region reports them least.`;
    const w = d.weekly;
    mk("c-regions", "line", { labels: w.dates, datasets: ["NR", "WR", "SR", "ER", "NER"].map((k, i) => ({ label: k, data: w[k], borderColor: PAL[i], borderWidth: 1.6 })) }, mg(dateTicks, axisTitle("", "GW")));
    mk("c-top", "bar", { labels: s.top15.names, datasets: [{ data: s.top15.mu, backgroundColor: C.leaf }] }, { indexAxis: "y", plugins: { legend: { display: false } }, scales: { x: { grid: { color: C.line } }, y: { grid: { display: false } } } });
    const yrs = s.yearly_twh.years.filter((y) => y >= 2019), off = s.yearly_twh.years.indexOf(2019);
    mk("c-twh", "bar", { labels: yrs, datasets: ["NR", "WR", "SR", "ER", "NER"].map((k, i) => ({ label: k, data: s.yearly_twh[k].slice(off), backgroundColor: PAL[i] })) }, { scales: { x: { stacked: true, grid: { display: false } }, y: { stacked: true, grid: { color: C.line } } } });
    const regs = Object.keys(sh).sort((a, b) => sh[b] - sh[a]);
    mk("c-short", "bar", { labels: regs, datasets: [{ data: regs.map((r) => sh[r]), backgroundColor: regs.map((r) => (r === worst ? C.amber : C.leaf)) }] }, { plugins: { legend: { display: false } }, ...axisTitle("", "% of state-days") });
    const t = s.top6_trend, names = Object.keys(t).filter((k) => k !== "years");
    mk("c-top6", "line", { labels: t.years, datasets: names.map((n, i) => ({ label: n, data: t[n], borderColor: PAL[i] })) });
  },

  async solar() {
    const s = await load("scada");
    $("sl-lede").textContent = `Solar supplied ${s.solar_share_pct}% of generation since ${s.range[0].slice(0, 7)}. As it floods the midday grid, net demand falls, then climbs by up to ${s.max_evening_ramp} GW per hour in the evening.`;
    const keys = Object.keys(s.duck);
    $("duck-pick").innerHTML = keys.map((k, i) => `<button aria-pressed="${i === keys.length - 1}" data-k="${k}">${k.slice(0, 4)}</button>`).join("");
    const draw = (k) => { const q = s.duck[k];
      mk("c-duck", "line", { labels: s.slots.map((h) => `${String(Math.floor(h)).padStart(2, "0")}:${String(Math.round((h % 1) * 60)).padStart(2, "0")}`),
        datasets: [{ label: "Demand", data: q.demand_met_mw, borderColor: C.mint, borderWidth: 3 }, { label: "Net demand", data: q.net_demand_met_mw, borderColor: C.forest }, { label: "Solar", data: q.solar_mw, borderColor: C.amber, borderDash: [5, 4] }] },
        mg({ scales: { x: { ticks: { maxTicksLimit: 12 } } } }, axisTitle("", "GW"))); };
    draw(keys.at(-1));
    $("duck-pick").onclick = (e) => { const b = e.target.closest("button"); if (!b) return;
      [...$("duck-pick").children].forEach((x) => x.setAttribute("aria-pressed", x === b)); draw(b.dataset.k); };
    const g = Object.entries(s.mean_gen_gw).sort((a, b) => b[1] - a[1]);
    mk("c-gen", "bar", { labels: g.map((x) => x[0]), datasets: [{ data: g.map((x) => x[1]), backgroundColor: g.map((x) => (x[0] === "solar" ? C.amber : C.leaf)) }] }, { indexAxis: "y", plugins: { legend: { display: false } }, scales: { x: { grid: { color: C.line } }, y: { grid: { display: false } } } });
    mk("c-re", "line", { labels: s.re_share.months, datasets: ["solar", "wind", "hydro"].map((k, i) => ({ label: k, data: s.re_share[k], borderColor: [C.amber, C.teal, C.leaf][i], backgroundColor: [C.amber, C.teal, C.leaf][i] + "99", fill: true })) },
      { scales: { y: { stacked: true, grid: { color: C.line } }, x: { ticks: { maxTicksLimit: 8 } } } });
    mk("c-ramp", "bar", { labels: HOURS, datasets: [{ data: s.ramp, backgroundColor: s.ramp.map((v) => (v > 0 ? C.leaf : C.amber)) }] }, { plugins: { legend: { display: false } }, ...axisTitle("Hour", "GW per hour") });
  },

  async frequency() {
    const s = await load("scada"), f = s.freq;
    $("fq-lede").textContent = "India's grid targets 50 Hz. Frequency below 49.90 Hz signals that demand is outrunning supply.";
    kpis("fq-kpis", [[f.mean.toFixed(3) + " Hz", "Mean frequency"], [f.std.toFixed(3) + " Hz", "Standard deviation"], [f.pct_in_band + "%", "Readings within 49.90 to 50.05 Hz", true], [f.pct_below_4990 + "%", "Readings below 49.90 Hz"]]);
    mk("c-freq", "bar", { labels: f.edges, datasets: [{ data: f.counts, backgroundColor: f.edges.map((e) => (e < 49.9 ? C.amber : C.leaf)), barPercentage: 1, categoryPercentage: 1 }] }, mg({ plugins: { legend: { display: false } }, scales: { x: { ticks: { maxTicksLimit: 8 } } } }, axisTitle("Hz", "15-minute readings")));
    heat("heat-corr", s.corr.m, s.corr.labels, s.corr.labels, { diverge: true, fmtFn: (v) => v.toFixed(2) });
  },

  async models() {
    const m = await load("models"), tk = Object.keys(m.test);
    $("md-lede").textContent = `${m.best} had the lowest validation error and was chosen as the final model. It scored ${m.test[m.best].MAPE}% on the test set, against ${m.test["Seasonal naive (lag 168)"].MAPE}% for repeating last week. Linear models beat the tree ensembles because lagged demand already carries most of the signal.`;
    const v = Object.entries(m.validation).sort((a, b) => a[1].MAE - b[1].MAE);
    mk("c-val", "bar", { labels: v.map((x) => x[0]), datasets: [{ data: v.map((x) => x[1].MAE / 1000), backgroundColor: v.map((_, i) => (i === 0 ? C.forest : C.mint)) }] }, { indexAxis: "y", plugins: { legend: { display: false } }, scales: { x: { grid: { color: C.line } }, y: { grid: { display: false } } } });
    table("md-test", ["Model", "MAE (MW)", "MAPE %", "R²"], tk.map((k) => [k, fmt(m.test[k].MAE), m.test[k].MAPE, m.test[k].R2]), tk.indexOf(m.best));
    $("md-split").textContent = `Chronological split. Train: ${m.split.train}. Validation: ${m.split.validation}. Test: ${m.split.test}.`;
    const best = Object.keys(m.classifiers).sort((a, b) => m.classifiers[b].F1 - m.classifiers[a].F1)[0];
    table("md-cls", ["Model", "Precision", "Recall", "F1", "ROC AUC"], Object.entries(m.classifiers).map(([k, c]) => [k, c.precision, c.recall, c.F1, c.ROC_AUC]), Object.keys(m.classifiers).indexOf(best));
    const im = Object.keys(m.imbalance);
    mk("c-imb", "bar", { labels: im, datasets: ["precision", "recall", "F1"].map((k, i) => ({ label: k, data: im.map((n) => m.imbalance[n][k]), backgroundColor: [C.mint, C.forest, C.lime][i] })) }, { scales: { y: { max: 1, grid: { color: C.line } } } });
    mk("c-cv", "bar", { labels: ["Fold 1", "Fold 2", "Fold 3", "Fold 4"], datasets: Object.entries(m.cv).map(([k, a], i) => ({ label: k, data: a.map((x) => x / 1000), backgroundColor: PAL[i] })) }, axisTitle("", "MAE (GW)"));
  },

  async clusters() {
    const [s, p] = await Promise.all([load("states"), load("pca")]), c = s.clusters;
    $("cl-lede").textContent = `K-means groups ${Object.values(c.members).flat().length} states into ${c.k} demand-profile clusters (silhouette ${c.silhouette}). PCA shows that ${p.n90} components explain 90% of the variance in ${p.input_columns} daily grid features.`;
    mk("c-prof", "line", { labels: MONTHS, datasets: Object.entries(c.profiles).map(([k, a], i) => ({ label: `Cluster ${+k + 1} (n=${c.members[k].length})`, data: a, borderColor: [C.forest, C.amber, C.lime][i], pointRadius: 3 })) });
    $("cl-members").innerHTML = Object.entries(c.members).map(([k, a], i) => `<div class="cluster-block"><b>Cluster ${+k + 1}</b> (${a.length})<div class="chips">${a.map((n) => `<span class="chip">${n}</span>`).join("")}</div></div>`).join("");
    mk("c-scree", "bar", { labels: p.explained.map((_, i) => i + 1), datasets: [{ label: "Each component", data: p.explained, backgroundColor: C.leaf }, { type: "line", label: "Cumulative", data: p.cumulative, borderColor: C.amber, pointRadius: 3 }] }, axisTitle("Component", "%"));
    const t = (y) => (y - 2018) / 8;
    mk("c-pca", "scatter", { datasets: [{ data: p.points.map((q) => ({ x: q[0], y: q[1] })), pointRadius: 3, backgroundColor: p.points.map((q) => `rgb(${mix(t(q[2]), [190, 230, 200], [15, 77, 42])})`) }] },
      { plugins: { legend: { display: false } }, interaction: { mode: "nearest" }, ...axisTitle("PC1", "PC2") });
  },

  async quality() {
    const [s, o] = await Promise.all([load("states"), load("overview")]), cl = s.cleaning;
    $("dq-lede").textContent = "Real grid data has gaps. These are the checks applied before analysis, and what they removed.";
    kpis("dq-kpis", [[fmt(cl.raw_rows), "Raw state rows"], [fmt(cl.clean_rows), "Rows after cleaning", true], [cl.entities, "States and UTs kept"], [o.missing_daily_dates, "Calendar dates missing from daily data"]]);
    const f = Object.entries(cl.flags);
    mk("c-flags", "bar", { labels: f.map((x) => x[0]), datasets: [{ data: f.map((x) => x[1]), backgroundColor: C.amber }] }, { indexAxis: "y", plugins: { legend: { display: false } }, scales: { x: { grid: { color: C.line } }, y: { grid: { display: false } } } });
    $("dq-excl").innerHTML = cl.excluded_entities.map((n) => `<span class="chip">${n}</span>`).join("");
  },
};


/* ---------- Statistics, preparation, tuning and delivery pages: native tables + the notebook's own figures ---------- */
const tblHTML = (head, rows, best = -1) => `<table class="tbl"><thead><tr>${head.map((x) => `<th>${x}</th>`).join("")}</tr></thead><tbody>${rows.map((r, i) => `<tr class="${i === best ? "best" : ""}">${r.map((c) => `<td>${typeof c === "number" ? (Number.isInteger(c) && c > 1900 && c < 2100 ? String(c) : fmt(c, Number.isInteger(c) ? 0 : 3)) : c}</td>`).join("")}</tr>`).join("")}</tbody></table>`;
const CUS = {
  async describe() { const d = (await load("demand")).describe; return tblHTML(["Series", "Mean GW", "Median", "SD", "Min", "Max", "Skew", "CV %", "Load factor"], Object.entries(d).map(([k, v]) => [k, v.mean, v.median, v.std, v.min, v.max, v.skew, v.cv, v.load_factor])); },
  async prob() { const p = (await load("demand")).probabilities; return tblHTML(["Event", "Probability"], Object.entries(p).map(([k, v]) => [k, (v * 100).toFixed(1) + "%"])); },
  async ci() { const d = await load("demand"); return tblHTML(["Year", "Days", "Mean GW", "95% low", "95% high"], d.yearly_ci.map((r) => [String(r.year), r.days, r.mean, r.lo, r.hi])) + `<p class="note">Compound annual growth 2019 to 2023: ${d.cagr_pct}%.</p>`; },
  async flags() { const c = (await load("states")).cleaning; return tblHTML(["Rule", "Rows flagged"], Object.entries(c.flags)) + `<p class="note">${fmt(c.raw_rows)} raw rows became ${fmt(c.clean_rows)} clean rows across ${c.entities} states and UTs.</p>`; },
  async cls() { const m = (await load("models")).classifiers; return tblHTML(["Model", "Accuracy", "Precision", "Recall", "F1", "ROC AUC"], Object.entries(m).map(([k, c]) => [k, c.accuracy, c.precision, c.recall, c.F1, c.ROC_AUC]), 0); },
  async imb() { const m = (await load("models")).imbalance; return tblHTML(["Strategy", "Accuracy", "Precision", "Recall", "F1", "PR AUC"], Object.entries(m).map(([k, c]) => [k, c.accuracy, c.precision, c.recall, c.F1, c.PR_AUC])); },
  async val() { const m = await load("models"); const e = Object.entries(m.validation).sort((a, b) => a[1].MAE - b[1].MAE); return tblHTML(["Model", "MAE (MW)", "MAPE %", "R²"], e.map(([k, v]) => [k, v.MAE, v.MAPE, v.R2]), 0); },
  async cv() { const m = (await load("models")).cv; return tblHTML(["Model", "Fold 1", "Fold 2", "Fold 3", "Fold 4", "Mean"], Object.entries(m).map(([k, a]) => [k, ...a, a.reduce((x, y) => x + y) / 4])); },
  async test() { const m = await load("models"); const e = Object.entries(m.test); return tblHTML(["Model", "MAE (MW)", "RMSE (MW)", "MAPE %", "R²"], e.map(([k, v]) => [k, v.MAE, v.RMSE, v.MAPE, v.R2]), e.findIndex(([k]) => k === m.best)); },
};
CUS.hyp = async () => { const nb = await load("notebook"); return `<div class="hyp-grid">${nb.hyp.map((t) => `<article class="hyp"><header><h4>${t.name}</h4><span class="badge ${t.reject ? "rej" : "keep"}">${t.reject ? "Reject H0" : "Fail to reject H0"}</span></header><p class="q">${t.q}</p><dl><dt>Null (H0)</dt><dd class="h">${t.h0}</dd><dt>Alternative (H1)</dt><dd class="h">${t.h1}</dd><dt>Test</dt><dd>${t.test}. ${t.why}</dd><dt>Result</dt><dd>${t.res}</dd><dt>Conclusion</dt><dd class="concl">${t.meaning}</dd></dl></article>`).join("")}</div>`; };
const F = (c, n = 1) => Array.from({ length: n }, (_, k) => [c, k]);
const UNITS = [
  { id: "stats", nav: "Probability & distributions", title: "Probability and distributions", lede: "Descriptive statistics, conditional probability, sampling, distributions and confidence intervals, all on national hourly demand.", blocks: [
    { h: "Descriptive statistics", custom: "describe", figs: F(9), p: "Histogram of national demand with mean and median, and boxplots by region." },
    { h: "Conditional probability and Bayes' rule", custom: "prob", p: "A high-demand hour is one above the 90th percentile. The direct and Bayes calculations of P(Summer | High) agree at 0.320.", figs: F(12) },
    { h: "Sampling and the Central Limit Theorem", figs: F(14), facts: "clt", p: "Sample means become bell-shaped as the sample size grows, even though demand itself is not normal." },
    { h: "Probability distributions", figs: [[16, 0], [18, 0]], facts: "dist", p: "Normal, Binomial, Poisson and Uniform models fitted to the data, with Q-Q plots." },
    { h: "Confidence intervals", custom: "ci", figs: F(21), p: "Yearly mean demand, with t-based and bootstrap intervals that agree closely." } ] },
  { id: "prep", nav: "Data preparation", title: "Data preparation and exploration", lede: "Python and NumPy, Pandas handling, cleaning, feature engineering, preprocessing, EDA and outlier detection.", blocks: [
    { h: "Python basics", tbl: "region_load", p: "A Region class with a load_factor() method ranks regions. The Northern region has the highest hourly peak, 80.8 GW. The Western region has the highest load factor." },
    { h: "NumPy", facts: "numpy" },
    { h: "Pandas: loading, filtering, aggregation", tbl: "twh", p: "Western region state-days above 400 MU: 3,795 (Maharashtra 2,586, Gujarat 1,208, MP 1). Yearly energy summed from states matches the national table to within 0.1%." },
    { h: "Data cleaning", facts: "cleaning", custom: "flags", figs: F(33), p: "Share of missing values in each of the 144 daily-table columns. Excluded entities are listed under Data quality." },
    { h: "Outlier detection", figs: F(37), p: "IQR flagged 0 days and the z-score flagged 0, because of the upward trend. A rolling robust z-score flagged 25 days, including the 2020 lockdown. Most extreme dates: 2021-11-05, 2022-08-15, 2020-11-15, 2020-11-16." },
    { h: "Feature engineering and preprocessing", facts: "features", figs: F(41), p: "Effect of standard, min-max and robust scaling. The season label is one-hot encoded for the models and compared against ordinal encoding." },
    { h: "Exploratory data analysis", figs: [[43, 0], [44, 0], [45, 0]] } ] },
  { id: "techniques", nav: "Modelling techniques", title: "Modelling techniques", lede: "Preprocessing pipelines, regression, classification, clustering, PCA and time series.", blocks: [
    { h: "Preprocessing pipeline and chronological split", p: "A ColumnTransformer scales numeric features and one-hot encodes season, inside a scikit-learn Pipeline with each model. Data is split by time, never shuffled.", tbl: "split", figs: F(48) },
    { h: "Regression", tbl: "regression_base", p: "Linear and ridge regression beat the seasonal-naive baseline by a wide margin." },
    { h: "Classification: peak hours", custom: "cls", p: "A peak hour is one at or above the 85th percentile of its day." },
    { h: "Clustering", figs: [[54, 0], [55, 0]], p: "K-Means with elbow and silhouette scores, then hierarchical clustering with Ward linkage. Three clusters were used (silhouette 0.27)." },
    { h: "Dimensionality reduction (PCA)", figs: F(57), p: "102 daily columns reduce to 24 components for 90% of the variance. PC1 explains 29.7% and PC2 14.9%." },
    { h: "Time-series analysis", figs: [[59, 0], [60, 0], [61, 0]], p: "STL decomposition, ADF stationarity test, ACF and PACF, then 56-day forecasts from seasonal naive, Holt-Winters and SARIMA(1,1,1)(1,0,1)7." } ] },
  { id: "tuning", nav: "Tuning & explainability", title: "Tuning, validation and explainability", lede: "Imbalanced data, ensembles, tuning, cross-validation, SHAP, LIME and AutoML.", blocks: [
    { h: "Imbalanced data: state shortage days", custom: "imb", p: "Shortages are rare (3.4% of test state-days). Without resampling, accuracy is 96.6% but recall is only 8%. Every resampling strategy raises recall to about 54%." },
    { h: "Ensemble methods", custom: "val", p: "Validation results for all regression models, sorted by error. Ensembles did not beat linear models here." },
    { h: "Hyperparameter tuning", figs: F(70), tbl: "random_search", p: "Grid search over decision-tree depth and leaf size, and randomized search over HistGradientBoosting. The table shows the best random-search trials." },
    { h: "Cross-validation", custom: "cv", p: "4-fold time-series cross-validation with a 24-hour gap, MAE in MW." },
    { h: "Final model on the test set", custom: "test", figs: F(75, 2), p: "Day-ahead hourly forecast against actual for three weeks of the test period, test residuals, and validation MAE for every model." },
    { h: "Model interpretation: SHAP", figs: F(77, 2), p: "SHAP summary and permutation importance for the random forest." },
    { h: "Model interpretation: LIME", figs: F(78), tbl: "lime", p: "LIME explanation of the highest-demand test hour. Yesterday's demand (lag_24) dominates." },
    { h: "AutoML basics", p: "A simple random search tries four model families (ridge, KNN, decision tree, HistGradientBoosting) with random settings, up to 24 trials or 90 seconds, and ranks them by validation MAE. The executed notebook did not store the leaderboard, so rerun section 4.7 to see it." } ] },
  { id: "hypothesis", nav: "Hypothesis testing", title: "Hypothesis testing and decision analysis", lede: "Each test states what is assumed (H0), what is claimed instead (H1), the result, and what it means for the grid. Significance level is 0.05 throughout.", blocks: [
    { h: "Key terms", tbl: "terms" },
    { h: "Hypothesis tests", custom: "hyp", p: "Seven tests on demand and shortage data. A green badge means H0 was rejected; an amber badge means there was not enough evidence to reject it." },
    { h: "Results at a glance", tbl: "hypothesis" },
    { h: "Which seasons differ? (Tukey post-hoc test)", tbl: "tukey", figs: F(83), p: "For each pair, H0 says the two season means are equal. Every pair is rejected except summer and post-monsoon. The right panel shows the share of state-days with a shortage by region." },
    { h: "Type I and Type II errors", tbl: "power", figs: F(85), p: "Each cell is the share of 500 simulated experiments that rejected H0. In the first row H0 is true, so every rejection is a Type I error, and the rate stays near 5%. In the other rows H1 is true, so the number is power. Small shifts need many days to detect." },
    { h: "Decision-making under uncertainty", figs: F(86), p: "A missed peak is costed at 10 times a false alarm. The best alert threshold is chosen by minimum expected cost, not the default 0.5." },
    { h: "Bias-variance trade-off", tbl: "bias_variance", figs: F(88), p: "Training error falls as trees get deeper, but validation and cross-validation error bottom out near depth 8 to 10 and then rise. Shallow trees underfit (high bias); deep trees overfit (high variance). MAE in MW." },
    { h: "Classification metrics", figs: F(90), tbl: "classification_report", p: "Confusion matrix, ROC and precision-recall curves for the three classifiers. The table is the logistic regression report." } ] },
  { id: "stories", nav: "Visual stories", title: "Visual stories and key insights", lede: "Basic and advanced plots, correlations, the duck curve, an interactive dashboard and the key insights.", blocks: [
    { h: "Basic plots from SCADA data", figs: F(92), p: "Line, bar, histogram and scatter plots." },
    { h: "Correlations and pairplot", figs: F(94, 2), p: "Heatmap and pairplot of generation, demand and frequency." },
    { h: "Duck curve story dashboard", figs: F(96), p: "Net demand, monthly renewable share and the hourly ramp, in one multi-plot layout." },
    { h: "Interactive dashboard", p: "This dashboard is the interactive version. The notebook also exports a Plotly dashboard (outputs/interactive_dashboard.html) with daily demand, monthly load curves, test forecast and a model leaderboard." },
    { h: "Insights", facts: "insights", p: "The five findings from the notebook's storytelling section." },
    { h: "Visualization practices used here", facts: ["One green palette across every chart, with amber reserved for the thing that needs attention (weekends, the worst region, low frequency).", "Every chart has a title that says what it shows, labeled axes with units, and a sentence of context.", "Heatmaps use a single-hue scale; the correlation matrix uses green for positive and amber for negative.", "Legends are clickable, and hover shows exact values."] } ] },
  { id: "deployment", nav: "Deployment & monitoring", title: "Deployment and monitoring", lede: "Pipelines, a FastAPI service, monitoring, versioning, retraining and an end-to-end forecast.", blocks: [
    { h: "Model versioning", tbl: "model_card", p: "The final model is saved with joblib and registered with a version, training window, test metrics and a checksum." },
    { h: "Serving with FastAPI", tbl: "api", p: "Endpoints: GET /health, GET /model-card and POST /predict. Missing features and non-positive lag values are rejected with status 422." },
    { h: "Monitoring and drift", figs: F(106), tbl: "drift", p: "Weekly test MAPE with an alert line at 1.5 times the mean, and the Population Stability Index for key features (below 0.1 stable, above 0.25 high drift)." },
    { h: "Retraining", figs: F(108), tbl: "retrain", p: "A static model gets worse over time; retraining every quarter keeps error lower in most quarters." },
    { h: "Next-day forecast", figs: F(110), facts: ["next_day"], p: "The end-to-end application rebuilds features from the last three weeks and forecasts the next 24 hours." },
    { h: "Project summary", tbl: "summary" } ] },
];
async function renderUnit(u) {
  const nb = await load("notebook"), root = $(u.id).querySelector(".stack");
  for (const b of u.blocks) {
    const facts = b.facts ? (Array.isArray(b.facts) ? b.facts.map((x) => nb.facts[x] || x) : [].concat(nb.facts[b.facts])) : null;
    const fl = (facts || []).map((x) => (Array.isArray(x) ? x : [x])).flat();
    const card = document.createElement("div"); card.className = "card";
    card.innerHTML = `<h3>${b.h}</h3>${b.p ? `<p class="txt sub">${b.p}</p>` : ""}${fl.length ? `<ul class="facts">${fl.map((x) => `<li>${x}</li>`).join("")}</ul>` : ""}` +
      (b.custom ? await CUS[b.custom]() : "") + (b.tbl ? tblHTML(nb[b.tbl].head, nb[b.tbl].rows) + (nb[b.tbl].note ? `<p class="sub">${nb[b.tbl].note}</p>` : "") : "") +
      (b.figs || []).map(([c, k]) => `<figure><img loading="lazy" src="img/c${c}_${k}.png" alt="${b.h}"></figure>`).join("");
    root.appendChild(card);
  }
}
UNITS.forEach((u) => {
  const s = document.createElement("section"); s.id = u.id; s.className = "page"; s.hidden = true;
  s.innerHTML = `<header class="page-head"><h1>${u.title}</h1><p>${u.lede}</p></header><div class="stack"></div>`;
  document.querySelector("main").appendChild(s);
  pages[u.id] = () => renderUnit(u);
});

const MENU = [["", [["overview", "Overview"]]], ["Explore", [["demand", "Demand patterns"], ["regions", "Regions & states"], ["solar", "Solar & duck curve"], ["frequency", "Grid frequency"]]],
  ["Data", [["prep", "Data preparation"], ["quality", "Data quality"]]], ["Statistics", [["stats", "Probability & distributions"], ["hypothesis", "Hypothesis testing"]]],
  ["Modelling", [["techniques", "Modelling techniques"], ["models", "Forecast models"], ["clusters", "Clusters & PCA"], ["tuning", "Tuning & explainability"]]],
  ["Delivery", [["stories", "Visual stories"], ["deployment", "Deployment & monitoring"]]]];
$("navList").innerHTML = MENU.map(([g, it]) => (g ? `<p class="nav-h">${g}</p>` : "") + it.map(([id, l]) => `<a href="#${id}">${l}</a>`).join("")).join("");
const done = new Set();
async function route() {
  const id = pages[location.hash.slice(1)] ? location.hash.slice(1) : "overview";
  document.querySelectorAll(".page").forEach((p) => (p.hidden = p.id !== id));
  document.querySelectorAll("nav a").forEach((a) => a.classList.toggle("active", a.getAttribute("href") === "#" + id));
  $("sidebar").classList.remove("open"); $("menuToggle").setAttribute("aria-expanded", "false");
  window.scrollTo(0, 0);
  if (!done.has(id)) { done.add(id); try { await pages[id](); } catch (e) { done.delete(id); console.error(e); } }
  else Object.values(charts).forEach((c) => c.resize());
}
$("menuToggle").onclick = () => { const o = $("sidebar").classList.toggle("open"); $("menuToggle").setAttribute("aria-expanded", o); };
addEventListener("hashchange", route);
route();
