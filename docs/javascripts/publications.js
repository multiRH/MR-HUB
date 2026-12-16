// Publications page: the type filter (All / Journals / Chapters / Conference papers) and the chart of
// publications per year, drawn with Plotly. Runs on every page load (through Material's document$, which also
// covers instant navigation if it is turned on again) and does nothing on pages without these elements.
// Plotly (docs/javascripts/vendor, MIT) is loaded only here.
(function () {
  "use strict";

  const PLOTLY_URL = new URL("vendor/plotly-basic-4.3.1.min.js", document.currentScript.src).href;
  // Categorical slots 1-3 of the validated default palette, stepped for each scheme (dataviz checks).
  const COLORS = {
    light: { journal: "#257de0", proceedings: "#f47230", chapter: "#00b894" },
    dark: { journal: "#338ced", proceedings: "#e76624", chapter: "#00a888" },
  };
  let plotly = null;
  let observer = null;

  function loadPlotly() {
    if (window.Plotly) return Promise.resolve(window.Plotly);
    if (!plotly) {
      plotly = new Promise(function (resolve, reject) {
        const script = document.createElement("script");
        script.src = PLOTLY_URL;
        script.onload = function () { resolve(window.Plotly); };
        script.onerror = reject;
        document.head.appendChild(script);
      });
    }
    return plotly;
  }

  function cssVar(name) {
    return getComputedStyle(document.body).getPropertyValue(name).trim();
  }

  function draw(element, kind) {
    const data = JSON.parse(element.dataset.chart);
    const scheme = document.body.getAttribute("data-md-color-scheme") === "slate" ? "dark" : "light";
    const kinds = data.kinds.filter(function (k) { return kind === "all" || k.key === kind; });
    const years = data.years.map(String);
    const surface = cssVar("--md-default-bg-color") || "#ffffff";
    const text = cssVar("--md-default-fg-color");
    const muted = cssVar("--md-default-fg-color--light");
    const grid = cssVar("--md-default-fg-color--lightest");
    const traces = kinds.map(function (k) {
      return {
        type: "bar",
        name: k.label,
        x: years,
        y: data.counts[k.key],
        marker: { color: COLORS[scheme][k.key], line: { color: surface, width: 2 } },
        hovertemplate: "%{x}: %{y} " + k.label.toLowerCase() + "<extra></extra>",
      };
    });
    const totals = years.map(function (_, i) {
      return kinds.reduce(function (sum, k) { return sum + data.counts[k.key][i]; }, 0);
    });
    const most = Math.max.apply(null, totals.concat([1]));
    const annotations = years
      .map(function (_, i) {
        // x is the category index: a year string here would be read as a coordinate (x = 2021) on the axis.
        return { x: i, y: totals[i], text: String(totals[i]), showarrow: false, yanchor: "bottom", yshift: 2,
                 font: { color: text, size: 13 } };
      })
      .filter(function (a) { return a.y > 0; });
    const layout = {
      barmode: "stack",
      barcornerradius: 4,
      bargap: 0.35,
      height: 300,
      margin: { l: 36, r: 8, t: 12, b: 32 },
      paper_bgcolor: "rgba(0,0,0,0)",
      plot_bgcolor: "rgba(0,0,0,0)",
      font: { family: cssVar("--md-text-font-family") || "sans-serif", color: muted, size: 13 },
      showlegend: kinds.length > 1,
      // Above the plot, in the order of the filter buttons; Plotly grows the top margin to fit it on phones.
      legend: { orientation: "h", x: 0, y: 1.02, yanchor: "bottom", traceorder: "normal", font: { color: text } },
      xaxis: { type: "category", fixedrange: true, tickfont: { color: muted } },
      yaxis: { rangemode: "tozero", tickformat: "d", dtick: most <= 5 ? 1 : 2, gridcolor: grid, zeroline: false,
               fixedrange: true, range: [0, most * 1.18] },
      annotations: annotations,
      hoverlabel: { font: { family: cssVar("--md-text-font-family") || "sans-serif" } },
    };
    return loadPlotly().then(function (Plotly) {
      return Plotly.react(element, traces, layout, { displayModeBar: false, responsive: true });
    });
  }

  function applyFilter(kind) {
    document.querySelectorAll(".mrh-pub").forEach(function (entry) {
      entry.hidden = kind !== "all" && entry.dataset.kind !== kind;
    });
    // A year or type heading is shown only when one of its entries is.
    document.querySelectorAll(".mrh-pub-group").forEach(function (heading) {
      let node = heading.nextElementSibling;
      let visible = false;
      while (node && !node.classList.contains("mrh-pub-group")) {
        if (node.classList.contains("mrh-pub") && !node.hidden) visible = true;
        node = node.nextElementSibling;
      }
      heading.hidden = !visible;
    });
    document.querySelectorAll(".mrh-filter button").forEach(function (button) {
      button.setAttribute("aria-pressed", String(button.dataset.kind === kind));
    });
    const chart = document.querySelector(".mrh-pubs-chart");
    if (chart) draw(chart, kind);
  }

  function init() {
    const filter = document.querySelector(".mrh-filter");
    const chart = document.querySelector(".mrh-pubs-chart");
    if (!filter && !chart) return;
    let current = "all";
    if (filter) {
      filter.hidden = false;
      filter.addEventListener("click", function (event) {
        const button = event.target.closest("button[data-kind]");
        if (!button) return;
        current = button.dataset.kind;
        applyFilter(current);
      });
    }
    if (chart) {
      draw(chart, current);
      // Redraw with the other colours when the reader switches light / dark mode.
      if (observer) observer.disconnect();
      observer = new MutationObserver(function () { if (document.body.contains(chart)) draw(chart, current); });
      observer.observe(document.body, { attributes: true, attributeFilter: ["data-md-color-scheme"] });
    }
  }

  if (window.document$ && typeof window.document$.subscribe === "function") {
    window.document$.subscribe(init);
  } else {
    document.addEventListener("DOMContentLoaded", init);
  }
})();
