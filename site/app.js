"use strict";

const { disclosures, summary, scenarios } = globalThis.BASEL;
const $ = (id) => document.getElementById(id);
const number = (value, digits = 0) => new Intl.NumberFormat("vi-VN", {
  minimumFractionDigits: digits, maximumFractionDigits: digits,
}).format(Number(value));
const percent = (value, digits = 2) => number(value, digits) + "%";
const printedCar = (row) => percent(row.published_car_pct, row.published_car_pct.split(".")[1]?.length ?? 0);
const signed = (value, digits = 2) => (Number(value) > 0 ? "+" : "") + number(value, digits);
const date = (iso) => iso.split("-").reverse().join("/");
const shortDate = (iso) => iso.slice(5, 7) + "/" + iso.slice(2, 4);
const unique = (values) => [...new Set(values)];
const escapeHtml = (value) => String(value).replace(/[&<>"']/g, (char) => ({
  "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
})[char]);
const pathToSource = (row) => row.source_url + "#page=" + row.source_pdf_pages.split("–")[0];
const dot = (color) => '<i class="dot" aria-hidden="true" style="--dot:' + color + '"></i>';
const banks = unique(disclosures.map((row) => row.bank));
const palette = {
  VPBank: "#087058", VIB: "#7954a2", VietinBank: "#a35c28", Techcombank: "#354c94",
};
const options = (entries) => entries.map(([value, label]) =>
  '<option value="' + escapeHtml(value) + '">' + escapeHtml(label) + "</option>").join("");

const chartMetrics = {
  published_car_pct: ["CAR", "%", 1],
  own_funds_vnd_bn: ["Vốn tự có", "nghìn tỷ VND", 1000],
  total_rwa_vnd_bn: ["Tổng RWA", "nghìn tỷ VND", 1000],
  credit_rwa_vnd_bn: ["RWA tín dụng", "nghìn tỷ VND", 1000],
};
const bankYears = ["2021", "2022", "2023", "2024", "2025"].map((year) => year + "-12-31");
function chart(series, periods, dark = false, metric = "published_car_pct") {
  if (!series.length) return '<p class="empty">Chưa có công bố cho bộ lọc này.</p>';
  const w = 480, h = dark ? 156 : 209;
  const left = 37, right = w - 32, top = 16, bottom = h - 30;
  const [, unit, scale] = chartMetrics[metric];
  const isCar = metric === "published_car_pct";
  const values = series.flatMap(({ rows }) => rows.map((row) => Number(row[metric]) / scale));
  const maxValue = Math.max(...values);
  const step = isCar ? (dark ? 1 : 2) : 10 ** Math.floor(Math.log10(maxValue)) / 2;
  const low = isCar ? (dark ? Math.floor(Math.min(...values)) : Math.min(8, Math.floor(Math.min(...values)))) : 0;
  const high = isCar && !dark ? Math.max(16, 2 * Math.ceil(maxValue / 2)) : step * Math.ceil(maxValue / step);
  const tooltip = (row) => isCar ? printedCar(row) : number(Number(row[metric]) / scale, 2) + " " + unit;
  const firstTime = Date.parse(periods[0]), lastTime = Date.parse(periods.at(-1));
  const x = (period) => firstTime === lastTime ? (left + right) / 2
    : left + (Date.parse(period) - firstTime) * (right - left) / (lastTime - firstTime);
  const y = (value) => bottom - (Number(value) - low) / (high - low || 1) * (bottom - top);
  const tone = dark ? "#c2d5c9" : "#4a6059", grid = dark ? "#3b5d50" : "#d7dcd1";
  const ticks = Array.from({ length: Math.floor((high - low) / step) + 1 },
    (_, i) => low + i * step);
  const gridLines = ticks.map((tick) =>
    '<path d="M' + left + ' ' + y(tick) + 'H' + right + '" stroke="' + grid + '"/>' +
    '<text x="25" y="' + (y(tick) + 4) + '" text-anchor="end">' + number(tick) + '</text>').join("");
  const tickPeriods = periods.length > 7
    ? periods.filter((period, i) => i === 0 || i === periods.length - 1 || period.endsWith("-12-31"))
    : periods;
  const dates = tickPeriods.map((period) =>
    '<text x="' + x(period) + '" y="' + (h - 8) + '" text-anchor="middle">' + (periods.every((value) => value.endsWith("-12-31")) ? period.slice(0, 4) : shortDate(period)) + '</text>').join("");
  const paths = series.map(({ rows, color, label }) => {
    const points = rows.map((row) => [x(row.period), y(Number(row[metric]) / scale)]);
    const line = points.length > 1
      ? '<polyline points="' + points.map((point) => point.join(",")).join(" ") +
        '" fill="none" stroke="' + color + '" stroke-width="3" stroke-linejoin="round"/>'
      : "";
    const marks = rows.map((row, i) =>
      '<circle cx="' + points[i][0] + '" cy="' + points[i][1] + '" r="4.5" fill="' + color + '"><title>' +
      escapeHtml(label + " · " + date(row.period) + " · " + tooltip(row)) + '</title></circle>').join("");
    return line + marks;
  }).join("");
  const equivalent = series.map(({ label, rows }) => label + " " +
    rows.map((row) => date(row.period) + " " + tooltip(row)).join(", ")).join(". ");
  return '<svg viewBox="0 0 ' + w + ' ' + h + '" role="img" aria-label="' + escapeHtml(equivalent) +
    '" style="font-size:13px"><g fill="' + tone + '">' + gridLines + dates + "</g>" + paths + "</svg>";
}

const vp = disclosures.filter((row) => row.bank === "VPBank" && row.scope === "consolidated" && row.period >= "2025-12-31");
const latest = vp.at(-1);
const previous = vp.at(-2);
$("hero-car").textContent = printedCar(latest);
$("hero-delta").textContent = signed(latest.published_car_pct - previous.published_car_pct) + " đpt so với kỳ trước";
$("hero-period").textContent = date(latest.period) + " · Theo Thông tư 41";
$("hero-source").href = pathToSource(latest);
$("hero-source").target = "_blank";
$("hero-source").rel = "noopener";
$("hero-plot").innerHTML = chart([{ rows: vp, color: "#b9edb9", label: "VPBank TT41" }], vp.map((row) => row.period), true);
$("bank-count").textContent = banks.length;
$("pdf-count").textContent = unique(disclosures.map((row) => row.source_url)).length;
$("row-count").textContent = disclosures.length;
$("scenario-count").textContent = scenarios.length;
$("bank").insertAdjacentHTML("beforeend", options(banks.map((bank) => [bank, bank])));

const componentLabels = [
  ["credit", "Tín dụng khách hàng", "#277960"], ["counterparty", "Tín dụng đối tác", "#b07b32"],
  ["operational", "Hoạt động", "#718950"], ["market", "Thị trường", "#6477a7"],
];
let detailedRows = [];
let selectedPeriod = "";
const carMatches = (row) => row.check.startsWith("matched");
const rwaGap = (row) => row.check.endsWith("component_gap");
const historyKey = (row) => [row.bank, row.period, row.scope, row.framework].join("|");
const historyIndex = new Map(disclosures.map((row) => [historyKey(row), row]));

function renderHistoricalBridge(row) {
  const el = $("historical-bridge");
  if (!row) {
    el.innerHTML = "";
    return;
  }
  const priorDate = String(Number(row.period.slice(0, 4)) - 1) + row.period.slice(4);
  const prior = historyIndex.get(historyKey({ ...row, period: priorDate }));
  if (!prior?.total_rwa_vnd_bn || !carMatches(prior) || !carMatches(row)) {
    el.innerHTML = '<h4>So với cùng kỳ</h4><p class="subtext">Cần hai kỳ có đủ vốn, RWA và CAR tái tính khớp theo cùng khung báo cáo.</p>';
    return;
  }
  const rwa0 = Number(prior.total_rwa_vnd_bn), rwa1 = Number(row.total_rwa_vnd_bn);
  const cap0 = Number(prior.own_funds_vnd_bn), cap1 = Number(row.own_funds_vnd_bn);
  const capitalEffect = (cap1 - cap0) / rwa0 * 1e4;
  const riskEffect = (cap1 / rwa1 - cap1 / rwa0) * 1e4;
  const growth = (start, end) => signed(100 * (end / start - 1)) + "%";
  const sourceLink = '<a href="' + escapeHtml(pathToSource(prior)) +
    '" target="_blank" rel="noopener">' + date(prior.period) + "</a>";
  const effects = [
    ["Tăng trưởng vốn", growth(cap0, cap1)],
    ["Tăng trưởng tổng RWA", growth(rwa0, rwa1)],
    ["CAR do thay đổi vốn", signed(capitalEffect) + " bp"],
    ["CAR do thay đổi RWA", signed(riskEffect) + " bp"],
    ["CAR ròng tái tính", signed(capitalEffect + riskEffect) + " bp"],
  ];
  el.innerHTML = "<h4>So với cùng kỳ</h4><p>" + sourceLink + " → " + date(row.period) +
    "</p><dl>" + effects.map(([label, value]) => "<dt>" + label + "</dt><dd>" + value + "</dd>").join("") +
    '</dl><p class="subtext">Cầu nối số học, tính thay đổi vốn trước. Dùng tỷ lệ chưa làm tròn.</p>';
}

function renderComposition() {
  const row = detailedRows[Number($("observation").value)];
  renderHistoricalBridge(row);
  if (!row) {
    $("composition").innerHTML = '<p class="empty">Chưa có cấu phần RWA cho bộ lọc này.</p>';
    return;
  }
  const parts = componentLabels.map(([key, label, color]) =>
    [Number(row[key + "_rwa_vnd_bn"]), label, color]);
  const gap = Number(row.rwa_component_gap_vnd_bn);
  let foot = "Tổng RWA công bố " + number(row.total_rwa_vnd_bn, 2) + " tỷ VND.";
  if (row.rwa_total_kind === "derived") {
    foot = "Tổng RWA " + number(row.total_rwa_vnd_bn, 2) + " tỷ VND, tính từ các cấu phần.";
  }
  if (rwaGap(row)) {
    if (gap > 0) parts.push([gap, "Chênh so với tổng công bố", "#925420"]);
    foot += " Tổng công bố chênh " + signed(gap) + " tỷ VND so với các cấu phần.";
  }
  if (!carMatches(row)) foot += " CAR tái tính " + percent(row.recalculated_car_pct) +
    " so với công bố " + printedCar(row) + ".";
  const sum = parts.reduce((acc, [value]) => acc + value, 0);
  const stack = parts.map(([value, , color]) =>
    '<span style="width:' + (100 * value / sum) + '%;--dot:' + color + '"></span>').join("");
  const list = parts.map(([value, label, color]) =>
    '<li><span class="part-label">' + dot(color) + label + '</span><b>' + number(value, 2) + "</b></li>").join("");
  $("composition").innerHTML = '<div class="stack" aria-hidden="true">' + stack +
    '</div><ul class="parts">' + list + '</ul><p class="subtext">' + escapeHtml(foot) + "</p>";
}

function renderCoverage(baseRows, bank) {
  const headings = bankYears.map((period) => '<th scope="col">' + period.slice(0, 4) + "</th>").join("");
  const coverage = banks.map((name) => {
    const cells = bankYears.map((period) => {
      const matches = baseRows.filter((row) => row.bank === name && row.period === period);
      const detailed = matches.some((row) => row.total_rwa_vnd_bn);
      const kind = detailed ? "detail" : "ratio";
      if (!matches.length) return '<td aria-label="Thiếu công bố">—</td>';
      return '<td><button type="button" data-bank="' + escapeHtml(name) + '" data-period="' + period +
        '" data-kind="' + kind + '" aria-pressed="' + (bank === name && selectedPeriod === period) +
        '" aria-label="' + escapeHtml(name) + " " + period.slice(0, 4) + " · " +
        (detailed ? "Có vốn và RWA" : "Chỉ CAR") + '">' + (detailed ? "CAR + RWA" : "Chỉ CAR") + "</button></td>";
    }).join("");
    return '<tr><th scope="row">' + escapeHtml(name) + "</th>" + cells + "</tr>";
  }).join("");
  $("coverage").innerHTML = '<table><thead><tr><th scope="col">Ngân hàng</th>' + headings +
    "</tr></thead><tbody>" + coverage + "</tbody></table>";
}

function renderDisclosures() {
  const scope = $("scope").value, framework = $("framework").value, bank = $("bank").value;
  const windowType = $("window").value, metric = $("metric").value;
  const [label, unit] = chartMetrics[metric];
  $("trend-title").textContent = label + " theo kỳ báo cáo";
  $("trend-unit").textContent = unit;
  const baseRows = disclosures.filter((row) => row.scope === scope && (framework === "all" || row.framework === framework));
  const inWindow = (row) => windowType === "all" ||
    (windowType === "annual" ? bankYears.includes(row.period) : row.period.startsWith("2026"));
  const rows = baseRows.filter((row) => inWindow(row) && (bank === "all" || row.bank === bank));
  const plotRows = rows.filter((row) => row[metric]);
  const series = unique(plotRows.map((row) => row.bank + " · " + row.framework)).map((label) => {
    const items = plotRows.filter((row) => row.bank + " · " + row.framework === label);
    return { label, rows: items, color: palette[items[0].bank] };
  });
  const timeline = windowType === "annual" ? bankYears :
    unique(disclosures.filter(inWindow).map((row) => row.period)).sort();
  $("bank-plot").innerHTML = chart(series, timeline, false, metric);
  $("bank-legend").innerHTML = series.map(({ color, label }) =>
    "<span>" + dot(color) + escapeHtml(label) + "</span>").join("");
  const display = [...rows].sort((a, b) => b.period.localeCompare(a.period) || a.bank.localeCompare(b.bank));
  detailedRows = display.filter((row) => row.total_rwa_vnd_bn);
  $("observation").innerHTML = options(detailedRows.length
    ? detailedRows.map((row, i) => [i, row.bank + " · " + date(row.period) + " · " + row.framework])
    : [["", "Chưa có số liệu"]]);
  $("observation").disabled = detailedRows.length === 0;
  const selectedIndex = detailedRows.findIndex((row) => row.period === selectedPeriod);
  if (selectedIndex >= 0) $("observation").selectedIndex = selectedIndex;
  renderComposition();
  const gap = detailedRows.filter(rwaGap).length;
  const matched = detailedRows.filter(carMatches).length;
  let audit = rows.length + " quan sát · " + matched + " CAR tái tính khớp" +
    " · " + (rows.length - detailedRows.length) + " chỉ có tỷ lệ công bố";
  if (matched !== detailedRows.length) audit += " · " + (detailedRows.length - matched) + " chênh lệch CAR";
  if (gap) audit += " · " + gap + " chênh lệch cấu phần RWA";
  $("audit").textContent = audit;
  $("disclosure-rows").innerHTML = display.map((row) => {
    const [capital, rwa] = [row.own_funds_vnd_bn, row.total_rwa_vnd_bn]
      .map((value) => value ? number(value, row.source_unit === "triệu VND" ? 2 : 0) : "—");
    const rwaFlag = row.rwa_total_kind === "derived" ? "*" : "";
    const gapFlag = rwaGap(row)
      ? '<span class="warning" title="Có chênh lệch cấu phần RWA" aria-label="Có chênh lệch cấu phần RWA"> †</span>' : "";
    const carFlag = row.total_rwa_vnd_bn && !carMatches(row)
      ? '<span class="warning" title="CAR tái tính ' + percent(row.recalculated_car_pct) + '"> ‡</span>' : "";
    const periodCell = row.period === selectedPeriod ? '<td aria-current="date">' : "<td>";
    return "<tr><th scope='row'>" + escapeHtml(row.bank) + "</th>" + periodCell + date(row.period) +
      "</td><td>" + row.framework + "</td><td>" + printedCar(row) + carFlag + "</td><td>" + capital +
      "</td><td>" + rwa + rwaFlag + gapFlag + '</td><td><a href="' + escapeHtml(pathToSource(row)) +
      '" title="' + escapeHtml(row.source_title) + '" target="_blank" rel="noopener">PDF trang ' +
      escapeHtml(row.source_pdf_pages) + "</a></td></tr>";
  }).join("") || '<tr><td colspan="7">Chưa có công bố cho bộ lọc này.</td></tr>';
  renderCoverage(baseRows, bank);
}
["scope", "framework", "bank", "window", "metric"].forEach((id) => $(id).addEventListener("change", () => {
  if (id !== "metric") selectedPeriod = "";
  renderDisclosures();
}));
$("coverage").addEventListener("click", (event) => {
  const choice = event.target.closest("button[data-period]");
  if (!choice) return;
  $("bank").value = choice.dataset.bank;
  $("window").value = "annual";
  selectedPeriod = choice.dataset.period;
  renderDisclosures();
  const activated = [...$("coverage").querySelectorAll("button")].find((button) => button.ariaPressed === "true");
  activated?.focus();
});
$("observation").addEventListener("change", renderComposition);
renderDisclosures();

const plans = { sme_led: "Ưu tiên SME", balanced: "Cân bằng", mortgage_led: "Ưu tiên vay mua nhà" };
const limits = Object.fromEntries(Object.entries(summary.limits).map(([rule, rate]) => [rule, Number(rate) * 100]));
$("limits").textContent = "Ngưỡng mô phỏng · CAR " + percent(limits.car) + " · CET1 " +
  percent(limits.cet1) + " · Tier 1 " + percent(limits.tier1);

function renderSimulation() {
  const growth = $("growth").value, haircut = $("haircut").value;
  $("growth-output").textContent = percent(growth, 0);
  $("haircut-output").textContent = percent(haircut, 0);
  const rows = scenarios.filter((row) => row.growth_pct === growth && row.haircut_pct === haircut);
  const reachesTarget = (row) => row.meets_limits === "True";
  $("simulation").innerHTML = rows.map((row) => {
    const good = reachesTarget(row);
    const mix = summary.mix_pct_sme_retail_mortgage[row.plan];
    const target = limits.car * 100 / 15;
    return '<article class="scenario"><div class="scenario-head"><h4 style="margin:0">' + plans[row.plan] +
      '</h4><span class="scenario-score">' + percent(row.car_pct) +
      (good ? "<small>Đạt</small>" : '<small class="warning">Dưới ngưỡng</small>') +
      '</span></div><div class="scenario-track" aria-hidden="true"><b class="' + (good ? "" : "below") +
      '" style="width:' + (row.car_pct * 100 / 15) + '%"></b><i style="left:' + target +
      '%"></i></div><div class="scenario-meta"><span>SME / Bán lẻ / Nhà ở · ' + mix.join(" / ") +
      '%</span><span>CET1 ' + percent(row.cet1_pct) + ' · Tier 1 ' + percent(row.tier1_pct) +
      ' · Dư địa CAR ' + signed(Number(row.car_buffer_vnd) / 1e9) + " tỷ</span></div></article>";
  }).join("");
  const passed = rows.filter(reachesTarget).map((row) => plans[row.plan]);
  $("decision").textContent = passed.length === 0
    ? "Cả ba phương án dưới ít nhất một ngưỡng vốn của mô phỏng."
    : "Đạt cả ba ngưỡng vốn · " + passed.join(", ") + ". Vạch đứng là mục tiêu CAR " + percent(limits.car) + ".";
}

["growth", "haircut"].forEach((id) => $(id).addEventListener("input", renderSimulation));
renderSimulation();
const bridge = summary.bridge.car_bps;
const movements = [["capital", "Do thay đổi vốn"], ["rwa", "Do thay đổi RWA"], ["total", "Thay đổi CAR ròng"]];
$("bridge").innerHTML = '<div><h3>Cầu nối CAR hai kỳ giả lập</h3><p>' +
  percent(summary.before.ratios.car * 100) + " → " + percent(summary.after.ratios.car * 100) +
  "</p></div>" + movements.map(([key, label]) =>
  "<div><strong>" + signed(bridge[key]) + " bp</strong><p>" + label + "</p></div>").join("");
