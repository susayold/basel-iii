"use strict";

(() => {
  const { opening, limits, assumptions, choices } = globalThis.BASEL.planning;
  const el = (id) => document.getElementById("plan-" + id);
  const ratioNames = { car: "CAR", cet1: "CET1", tier1: "Tier 1" };
  const cash = (v) => number(Number(v) / 1e9, 2);
  const minimumCar = (rows) => percent(Math.min(...rows.map((row) => Number(row.car_pct))));
  const target = Number(limits.car) * 100;
  const availableGrowth = Object.keys(choices.adverse).map(Number);
  const scenarios = Object.entries(assumptions.scenarios);
  el("base-date").textContent = date(opening.date);
  el("scenario").innerHTML = options(scenarios.map(([key, scenario]) => [key, scenario.label]));
  el("scenario").value = "adverse";
  el("growth").innerHTML = options(availableGrowth.map((growth) => [growth, percent(growth, 0)]));
  el("growth").value = assumptions.baseline_growth_pct;
  el("target").textContent = "Mục tiêu " + percent(target, 1);

  function chart(before, funded) {
    const values = [opening, ...before, ...funded].map((row) => Number(row.car_pct));
    const min = Math.min(target, ...values), max = Math.max(target, ...values);
    const step = (max - min) > 8 ? 4 : (max - min) > 3 ? 2 : 1;
    const low = (Math.floor(min / step) - 1) * step;
    const high = (Math.ceil(max / step) + 1) * step;
    const x = (year) => 37 + year * 94;
    const y = (p) => 172 - (p - low) / (high - low) * 148;
    const ticks = Array.from({ length: (high - low) / step + 1 }, (_, i) => low + i * step);
    const grid = ticks.map((p) =>
      '<path class="plan-grid-line" d="M37 ' + y(p) + 'H333"/><text x="29" y="' + (y(p) + 4) +
      '" text-anchor="end">' + percent(p, 0) + '</text>').join("");
    const axis = ["Kỳ gốc", "+12 tháng", "+24 tháng", "+36 tháng"].map((label, i) =>
      '<text x="' + x(i) + '" y="195" text-anchor="middle">' + label + '</text>').join("");
    function series(rows, style, showBreaches) {
      const points = [opening, ...rows].map((row, i) => [x(i), y(row.car_pct), row]);
      return '<polyline class="' + style + '" points="' +
        points.map(([px, py]) => px + "," + py).join(" ") + '"/>' +
        points.slice(1).map(([px, py, row]) => {
          const breach = showBreaches && Number(row.car_buffer_vnd) < 0;
          return '<circle class="' + (breach ? "plan-breach-dot" : style) + '" cx="' + px +
            '" cy="' + py + '" r="' + (breach ? 5 : 3) + '"><title>Năm ' + row.year +
            " · CAR " + percent(row.car_pct) + (breach ? " · dưới mục tiêu" : "") + '</title></circle>';
        }).join("");
    }
    const alternate = before.map((row) => "năm " + row.year + " " + percent(row.car_pct)).join(", ");
    return '<svg viewBox="0 0 360 204" role="img" aria-label="CAR kỳ gốc ' + percent(opening.car_pct) +
      ", theo kế hoạch " + alternate + ". Mục tiêu " + percent(target, 1) + '">' + grid + axis +
      '<path class="plan-target-line" d="M37 ' + y(target) + 'H333"/>' +
      (funded.length ? series(funded, "plan-funded-line", false) : "") +
      series(before, "plan-given-line", true) + '</svg>';
  }

  const assumptionsFields = [
    ["Nợ xấu phát sinh / dư nợ đang trả đầu năm", "new_npl_pct"], ["Phục hồi / nợ xấu đầu năm", "cure_pct"],
    ["Xóa sổ / nợ xấu đầu năm", "writeoff_pct"], ["Bao phủ nợ xấu", "npl_coverage_pct"],
    ["Lợi nhuận trước dự phòng / dư nợ bình quân", "pre_provision_margin_pct"],
    ["Cổ tức / lãi sau thuế dương", "dividend_payout_pct"],
  ];
  const ledgerFields = [
    ["Dư nợ đầu năm", "opening_drawn_vnd"], ["Giải ngân mới", "originations_vnd"],
    ["Dư nợ cuối năm", "closing_drawn_vnd"], ["Nợ xấu đầu năm", "opening_npl_vnd"],
    ["Nợ xấu phát sinh", "new_npl_vnd"], ["Nợ xấu phục hồi", "cures_vnd"],
    ["Nợ xấu xóa sổ", "writeoffs_vnd"], ["Nợ xấu cuối năm", "closing_npl_vnd"],
    ["Dự phòng đầu năm", "opening_provision_vnd"], ["Dự phòng cuối năm", "closing_provision_vnd"],
    ["Chi phí dự phòng", "provision_expense_vnd"], ["Lợi nhuận trước dự phòng", "ppop_vnd"],
    ["Lợi nhuận sau thuế", "profit_after_tax_vnd"], ["Cổ tức", "dividends_vnd"],
    ["Lợi nhuận giữ lại", "retained_earnings_vnd"], ["Vốn tự có đầu năm", "opening_car_capital_vnd"],
    ["Vốn cổ phần bổ sung", "equity_issued_vnd"], ["Vốn tự có cuối năm", "car_capital_vnd"],
    ["RWA nhóm đang trả nợ", "performing_rwa_vnd"], ["RWA nhóm nợ xấu", "npl_rwa_vnd"],
    ["RWA khác", "other_rwa_vnd"], ["Tổng RWA", "total_rwa_vnd"],
    ["CET1", "cet1_pct"], ["Tier 1", "tier1_pct"], ["CAR", "car_pct"],
  ];
  function table(caption, headers, rows) {
    return '<table role="table"><caption>' + caption + '</caption><thead role="rowgroup"><tr role="row"><th scope="col">Chỉ tiêu</th>' +
      headers.map((v) => '<th scope="col">' + v + '</th>').join("") + '</tr></thead><tbody role="rowgroup">' +
      rows.map(([label, ...values]) => '<tr role="row"><th scope="row" role="rowheader">' + label + '</th>' +
        values.map((v, i) => '<td role="cell" data-label="' + headers[i] + '">' + v + '</td>').join("") +
        '</tr>').join("") + '</tbody></table>';
  }

  function ledger() {
    const scenario = choices[el("scenario").value];
    const selected = scenario[el("growth").value];
    const rows = el("ledger").value === "equity" ? selected.funded :
      el("ledger").value === "slower" ? scenario[selected.maximum_growth_pct].years : selected.years;
    el("ledger-view").innerHTML = table("Tỷ đồng, trừ các tỷ lệ (%)",
      rows.map((row) => date(row.date)), ledgerFields.map(([name, key]) =>
        [name, ...rows.map((row) => key.endsWith("_pct") ? percent(row[key]) : cash(row[key]))]));
  }

  function render() {
    const scenario = el("scenario").value, growth = Number(el("growth").value);
    const { years, funded, equity_vnd: equity, maximum_growth_pct: best, binding_year: binding,
      binding_ratio: ratio, first_car_breach: carBreach, first_breach: anyBreach } = choices[scenario][growth];
    const hasEquity = Number(equity) > 0;
    const bestLabel = best === null ? "Không có mức đạt" : best === availableGrowth.at(-1)
      ? "Đạt đến " + percent(best, 0) : percent(best, 0) + "/năm";
    const yearLabel = (year) => year == null ? "Đạt cả 3 năm" : "Năm " + year;
    el("kpis").innerHTML = [
      ["CAR dưới " + percent(target, 1), yearLabel(carBreach)],
      ["Ngưỡng vốn đầu tiên bị vi phạm", yearLabel(anyBreach)],
      ["Tăng trưởng giữ đủ vốn trên lưới", bestLabel],
    ].map(([label, value]) => '<div><span>' + label + '</span><strong>' + value + '</strong></div>').join("");
    el("chart").innerHTML = chart(years, hasEquity ? funded : []);
    el("chart").parentElement.querySelector(".plan-funded").hidden = !hasEquity;
    const slowerRows = best === null ? [] : choices[scenario][best].years;
    const lowerCar = slowerRows.length ? minimumCar(slowerRows) : "—";
    el("actions").innerHTML = table("So sánh với cùng giả định của kịch bản",
      ["Tăng trưởng/năm", "Vốn thêm (tỷ đồng)", "CAR thấp nhất"], [
        ["A · Giữ tăng trưởng đã chọn", percent(growth, 0), cash(equity), minimumCar(funded)],
        ["B · Giữ chính sách vốn", bestLabel, slowerRows.length ? "0" : "—", lowerCar],
      ]);
    const bindingNote = hasEquity ? " Cần bổ sung " + cash(equity) + " tỷ trước năm 1. " +
      ratioNames[ratio] + " năm " + binding + " quyết định số vốn cần thêm." : "";
    const growthNote = best === null ? " Các mức 0–30%/năm đã thử đều thiếu vốn ít nhất một năm." :
      " Với chính sách vốn hiện tại, mức cao nhất đã thử và đạt là " + percent(best, 0) + "/năm.";
    el("conclusion").textContent = "Ở mức tăng trưởng " + percent(growth, 0) + "/năm, " +
      (anyBreach ? "ngưỡng vốn đầu tiên bị vi phạm ở năm " + anyBreach + "." : "cả ba tỷ lệ vốn đạt trong ba năm.") +
      bindingNote + growthNote + (years.at(-1).cet1_exhausted ? " Quỹ đạo này dừng ở năm cạn CET1." : "");
    const lastVariant = el("ledger").value;
    const variants = [["unfinanced", "Tăng trưởng đã chọn"], ["equity", "A · Sau bổ sung vốn"]];
    if (best !== null) variants.push(["slower", "B · Giữ chính sách vốn"]);
    el("ledger").innerHTML = options(variants);
    if (variants.some(([id]) => id === lastVariant)) el("ledger").value = lastVariant;
    ledger();
    const inputs = assumptions.scenarios[scenario];
    el("reason").textContent = inputs.reason;
    el("assumptions").innerHTML = table("Tham số giả lập (%)", ["Năm 1", "Năm 2", "Năm 3"],
      assumptionsFields.map(([name, key]) => [name, ...inputs[key].map((v) => percent(v, 1))]));
    el("scope").textContent = "Nợ xấu kỳ gốc bằng 0. Trọng số nợ xấu giả định " +
      percent(assumptions.npl_risk_weight_pct, 0) + " trên dư nợ ròng. Thuế giả định " +
      percent(assumptions.tax_pct, 0) + ". Giải ngân cuối năm theo tỷ lệ SME, bán lẻ và nhà ở " +
      assumptions.new_loan_mix_pct.join("/") + ". RWA khác giữ ở mức kỳ gốc.";
  }

  el("scenario").addEventListener("change", render);
  el("growth").addEventListener("change", render);
  el("ledger").addEventListener("change", ledger);
  render();
})();
