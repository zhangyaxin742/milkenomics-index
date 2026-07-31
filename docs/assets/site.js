/* Milkenomics site loader.
 * Hard rule (AGENTS.md #1): this file renders results.json; it computes no
 * statistics. If Plotly or the JSON fails, charts degrade to a visible error
 * and the tables (built from the same JSON) remain.
 */
"use strict";

const Site = (() => {
  const PALETTE = { milk: "#1f6f8b", sent: "#b0413e", aux: "#8a8570" };

  async function loadResults() {
    const resp = await fetch("assets/results.json", { cache: "no-cache" });
    if (!resp.ok) throw new Error(`results.json HTTP ${resp.status}`);
    const r = await resp.json();
    if (r.meta.schema_version !== 1) throw new Error("Unsupported results schema version");
    return r;
  }

  function toXY(records) {
    return { x: records.map(d => d.date), y: records.map(d => d.value) };
  }

  const LAYOUT = {
    margin: { l: 55, r: 20, t: 30, b: 40 },
    paper_bgcolor: "rgba(0,0,0,0)",
    plot_bgcolor: "rgba(0,0,0,0)",
    font: { family: "Helvetica Neue, Arial, sans-serif", size: 12 },
    legend: { orientation: "h", y: -0.2 },
  };

  function plotlyMissing(el) {
    if (typeof Plotly !== "undefined") return false;
    el.innerHTML = '<p class="note">Chart unavailable (Plotly CDN failed to load); ' +
      'the underlying numbers are in <a href="assets/results.json">results.json</a>.</p>';
    return true;
  }

  function lineChart(el, traces, title, yTitles) {
    if (plotlyMissing(el)) return;
    const layout = { ...LAYOUT, title: { text: title, font: { size: 14 } } };
    if (yTitles) {
      layout.yaxis = { title: yTitles[0] };
      if (yTitles[1]) {
        layout.yaxis2 = { title: yTitles[1], overlaying: "y", side: "right" };
      }
    }
    Plotly.newPlot(el, traces, layout, { responsive: true, displayModeBar: false });
  }

  function irfChart(el, records, title) {
    const x = records.map(d => d.h);
    const traces = [
      { x, y: records.map(d => d.hi), line: { width: 0 }, showlegend: false, hoverinfo: "skip" },
      { x, y: records.map(d => d.lo), fill: "tonexty", fillcolor: "rgba(31,111,139,0.15)",
        line: { width: 0 }, name: "95% band" },
      { x, y: records.map(d => d.value), name: "IRF", line: { color: PALETTE.milk, width: 2 } },
    ];
    lineChart(el, traces, title, ["response"]);
  }

  function cell(v) { return typeof v === "number" ? v : String(v); }

  function buildTable(el, columns, rows) {
    const thead = `<tr>${columns.map(c => `<th>${c.label}</th>`).join("")}</tr>`;
    const body = rows.map(r =>
      `<tr>${columns.map(c => {
        const v = c.render ? c.render(r) : cell(r[c.key]);
        return `<td class="${typeof r[c.key] === "number" ? "num" : ""}">${v}</td>`;
      }).join("")}</tr>`).join("");
    el.innerHTML = `<table>${thead}${body}</table>`;
  }

  function verdictBadge(supported) {
    return supported
      ? '<span class="badge ok">supported</span>'
      : '<span class="badge no">not supported</span>';
  }

  function showError(err) {
    const el = document.getElementById("load-error");
    if (el) {
      el.style.display = "block";
      el.textContent = `Could not load results: ${err.message}. ` +
        "Raw artifacts are in the repository under results/.";
    }
    console.error(err);
  }

  return { loadResults, toXY, lineChart, irfChart, buildTable, verdictBadge, showError, PALETTE };
})();
