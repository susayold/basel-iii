"use strict";

(() => {
  const { attribution, disclosures } = globalThis.BASEL;
  const $ = (id) => document.getElementById(id);
  const scope = $("attribution-scope"), bank = $("attribution-bank"), period = $("attribution-period");
  const banks = [...new Set(attribution.map((row) => row.bank))];
  const number = (value, digits = 0) => Number(value).toLocaleString("vi-VN", {
    maximumFractionDigits: digits, minimumFractionDigits: digits,
  });
  const signed = (value, digits = 0) => {
    const rounded = Math.round(Math.abs(Number(value)) * 10 ** digits);
    return (rounded === 0 ? "" : Number(value) > 0 ? "+" : "−") + number(Math.abs(Number(value)), digits);
  };
  const bp = (value, digits = 0) => signed(value, digits) + " bp";
  const pct = (value) => number(value, 2) + "%";
  const growth = (value) => signed(value, 1) + "%";
  const years = (row) => row.start.slice(0, 4) + "–" + row.end.slice(0, 4);
  const attributed = (row) => row.status !== "ratio_only";
  const escape = (value) => String(value).replace(/[&<>"']/g, (char) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
  })[char]);
  const option = (value, label) => '<option value="' + escape(value) + '">' + escape(label) + "</option>";

  function pdfLink(url, pages, label) {
    const pdf = new URL(url);
    if (pdf.protocol !== "https:") return "";
    pdf.hash = "page=" + pages.split("–")[0];
    return '<a href="' + escape(pdf.href) + '" target="_blank" rel="noopener" title="PDF trang ' +
      escape(pages) + '">' + escape(label) + "</a>";
  }

  function sourceLink(row, side) {
    const start = side === "start";
    const [url, pages, date] = start ? [row.start_pdf, row.start_pages, row.start] :
      [row.end_pdf, row.end_pages, row.end];
    return pdfLink(url, pages, "PDF " + date.slice(0, 4));
  }

  function explanation(row) {
    if (!attributed(row)) return "Có CAR công bố. Thiếu vốn hoặc RWA để tách tác động.";
    const delta = Number(row.net_recalculated_bp);
    const c = Number(row.capital_effect_bp), r = Number(row.rwa_effect_bp);
    if (Math.abs(delta) < 10 && c * r < 0) return "Tác động của vốn và RWA gần triệt tiêu nhau.";
    if (c >= 0 && r <= 0 && delta < 0) return "RWA tăng nhanh hơn vốn, kéo CAR xuống.";
    if (c >= 0 && r <= 0 && delta > 0) return "Vốn tăng nhanh hơn RWA, đẩy CAR lên.";
    if (c <= 0 && r >= 0 && delta > 0) return "RWA giảm đủ để bù tác động của vốn giảm.";
    if (c <= 0 && r >= 0 && delta < 0) return "Vốn giảm lấn át tác động của RWA giảm.";
    if (c >= 0 && r >= 0) return "Vốn và RWA cùng hỗ trợ CAR.";
    return "Vốn và RWA cùng gây áp lực lên CAR.";
  }

  function renderCards() {
    $("attribution-cards").innerHTML = attribution.filter((row) =>
      row.scope === scope.value && row.window === "full").map((row) =>
      '<button class="attribution-card" type="button" data-bank="' + escape(row.bank) +
      '" aria-pressed="' + (row.bank === bank.value) + '"><span class="card-bank">' + escape(row.bank) +
      '</span><strong>' + bp(row.net_published_bp) + '</strong><span class="card-ratio">' + pct(row.car_start_pct) +
      " → " + pct(row.car_end_pct) + '</span><span class="card-takeaway">' + explanation(row) + "</span></button>"
    ).join("");
  }

  const parts = [
    ["credit", "Tín dụng khách hàng"],
    ["counterparty", "Tín dụng đối tác"],
    ["operational", "Hoạt động"],
    ["market", "Thị trường"],
  ];

  function renderRwa(row) {
    const el = $("attribution-rwa");
    if (!attributed(row)) {
      el.innerHTML = "";
      return;
    }
    const values = parts.map(([key, label]) => ({ label, value: Number(row[key + "_rwa_change_vnd_bn"]) }));
    const residual = Number(row.rwa_component_residual_change_vnd_bn);
    if (Math.abs(residual) >= 1) values.push({ label: "Chênh tổng và cấu phần", value: residual });
    el.innerHTML = '<details class="attribution-parts"><summary>RWA thay đổi ở cấu phần nào?</summary>' +
      '<dl><dt><b>Tổng RWA</b></dt><dd><b>' + signed(row.total_rwa_change_vnd_bn, 2) +
      " tỷ</b></dd>" + values.map(({ label, value }) => "<dt>" + label + "</dt><dd>" +
      signed(value, 2) + " tỷ</dd>").join("") + "</dl></details>";
  }

  function renderChart(row) {
    const el = $("attribution-chart");
    if (!attributed(row)) {
      el.innerHTML = '<p class="coverage-message">Kỳ này chỉ có CAR. Cần vốn tự có và RWA ở cả hai đầu kỳ để tính riêng từng hiệu ứng.</p>';
      return;
    }
    const effects = [
      ["Vốn tự có", Number(row.capital_effect_bp), "funds"],
      ["RWA", Number(row.rwa_effect_bp), "risk"],
      ["Thay đổi ròng", Number(row.net_recalculated_bp), "net"],
    ];
    const scale = Math.max(10, Math.ceil(Math.max(...effects.map(([, value]) => Math.abs(value))) / 50) * 50);
    const bars = effects.map(([label, value, kind]) => {
      const width = Math.abs(value) / scale * 50;
      const left = value >= 0 ? 50 : 50 - width;
      return '<div class="effect-row"><div class="effect-caption"><span>' + label + "</span><b>" +
        bp(value, 1) + '</b></div><div class="effect-track" aria-hidden="true"><span class="effect-bar ' + kind +
        '" style="left:' + left + "%;width:" + width + '%"></span></div></div>';
    }).join("");
    el.innerHTML = '<p class="note">' + years(row) + " · Đóng góp theo điểm cơ bản (bp)</p>" + bars +
      '<div class="effect-scale" aria-hidden="true"><span>−' + number(scale) + '</span><span>0</span><span>+' +
      number(scale) + "</span></div>";
  }

  function renderInterview(row) {
    const name = escape(row.bank);
    const scopeLabel = row.scope === "consolidated" ? "hợp nhất" : "riêng lẻ";
    const opening = "Trong " + years(row) + ", CAR " + scopeLabel + " của " + name +
      " đi từ " + pct(row.car_start_pct) + " lên mức " + pct(row.car_end_pct) +
      " (" + bp(row.net_published_bp) + " theo công bố).";
    const openingText = Number(row.net_published_bp) < 0 ? opening.replace(" lên mức ", " xuống ") : opening;
    if (!attributed(row)) {
      $("interview-case").innerHTML = "<blockquote><p>“" + openingText +
        " Các kỳ này chỉ có tỷ lệ công bố. Em cần vốn tự có và tổng RWA cùng phạm vi ở hai đầu kỳ để giải thích phần đóng góp của từng yếu tố.”</p></blockquote>";
      return;
    }
    const funding = "Vốn thay đổi " + growth(row.capital_growth_pct) + ", còn RWA thay đổi " +
      growth(row.rwa_growth_pct) + ". Tách theo công thức CAR, vốn đóng góp " + bp(row.capital_effect_bp) +
      " và RWA đóng góp " + bp(row.rwa_effect_bp) + ".";
    const biggest = parts.map(([key, label]) => [label, Number(row[key + "_rwa_change_vnd_bn"])])
      .sort((a, b) => Math.abs(b[1]) - Math.abs(a[1]))[0];
    const contribution = "Trong các cấu phần, RWA " + biggest[0].toLocaleLowerCase("vi-VN") +
      " biến động lớn nhất (" + signed(biggest[1] / 1000, 1) + " nghìn tỷ đồng).";
    const question = "Nếu được hỏi sâu hơn, em sẽ kiểm tra RWA tín dụng đổi do tăng dư nợ hay do thay đổi trọng số rủi ro.";
    const outcome = explanation(row);
    const sourceNote = row.status === "source_exception"
      ? " Một đầu kỳ có chênh lệch trong công bố. Cầu nối dùng vốn tự có và tổng RWA ghi trong PDF."
      : "";
    $("interview-case").innerHTML = "<blockquote><p>“" + openingText + " " + funding + " " +
      outcome + " " + contribution + "”</p></blockquote><p class='note'>" + question + sourceNote + "</p>";
    if (row.bank === "VPBank" && row.scope === "consolidated" &&
        row.start === "2023-12-31" && row.end === "2024-12-31" &&
        Number(row.car_start_pct) === 17.07 && Number(row.car_end_pct) === 15.50) {
      $("interview-case").insertAdjacentHTML("beforeend",
        '<div class="case-evidence" data-comparator-note="vpbank-2023-2024">' +
        '<p lang="vi"><strong>Cơ sở so sánh:</strong> CAR hợp nhất công bố gốc 17,07% → 15,50% là −157 bp. ' +
        'Nếu dùng 17,17% ở cột so sánh 2023 của báo cáo 2024 thì mức giảm là −167 bp. ' +
        'Chênh lệch này không giải thích nguyên nhân RWA thay đổi. ' +
        '<a href="#vpbank-2023-source-basis">Ghi chú và bảng nguồn</a>.</p>' +
        '<p lang="en"><strong>Comparison basis:</strong> As originally reported, consolidated CAR fell from 17.07% to 15.50% (−157 bp). ' +
        'Using the 17.17% 2023 comparator from the 2024 filing instead gives −167 bp. ' +
        'This does not explain why RWA changed. ' +
        '<a href="#vpbank-2023-source-basis">Source note and tables</a>.</p></div>');
    }
    if (row.bank === "VPBank" && row.start === "2022-12-31" && row.end === "2023-12-31") {
      const source = new URL(row.end_pdf);
      source.hash = "page=8";
      $("interview-case").insertAdjacentHTML("beforeend",
        '<p class="case-evidence">VPBank cho biết đợt phát hành riêng lẻ cho SMBC góp phần tăng vốn cấp 1 năm 2023. ' +
        '<a href="' + escape(source.href) + '" target="_blank" rel="noopener">Công bố Q4/2023, trang 8</a></p>');
    }
  }

  function renderAnnualSources(full) {
    const rows = disclosures.filter((row) =>
      row.bank === full.bank && row.scope === full.scope && row.framework === full.framework &&
      row.period >= full.start && row.period <= full.end && row.period.endsWith("-12-31"))
      .sort((a, b) => a.period.localeCompare(b.period));
    const scopeLabel = full.scope === "consolidated" ? "Hợp nhất" : "Riêng lẻ";
    const complete = rows.filter((row) => row.own_funds_vnd_bn && row.total_rwa_vnd_bn).length;
    $("annual-source-summary").textContent = full.bank + " · " + scopeLabel + " · " + complete +
      "/5 kỳ có CAR, vốn và RWA · Đơn vị tiền tệ: tỷ VND";
    const money = (value) => value ? number(value, 2) : "—";
    $("annual-source-rows").innerHTML = rows.map((row) => {
      const date = row.period.split("-").reverse().join("/");
      const carFlag = row.check.startsWith("car_mismatch")
        ? '<span class="warning" title="CAR tái tính ' + pct(row.recalculated_car_pct) + '"> ‡</span>' : "";
      const rwaFlag = row.rwa_total_kind === "derived" ? "*" : "";
      return '<tr role="row"><th scope="row" role="rowheader">' + date +
        '</th><td role="cell" data-label="CAR">' + pct(row.published_car_pct) + carFlag +
        '</td><td role="cell" data-label="Vốn tự có">' + money(row.own_funds_vnd_bn) +
        '</td><td role="cell" data-label="Tổng RWA">' + money(row.total_rwa_vnd_bn) + rwaFlag +
        '</td><td role="cell" data-label="RWA tín dụng">' + money(row.credit_rwa_vnd_bn) +
        '</td><td role="cell" class="annual-source-pdf">' +
        pdfLink(row.source_url, row.source_pdf_pages, "PDF trang " + row.source_pdf_pages) +
        '<span>' + escape(row.source_title) + "</span></td></tr>";
    }).join("");
  }

  function renderSelection() {
    const rows = attribution.filter((row) => row.bank === bank.value && row.scope === scope.value);
    const row = rows.find((item) => item.end === period.value && item.window === "yoy") || rows[0];
    renderAnnualSources(rows[0]);
    renderChart(row);
    renderRwa(row);
    renderInterview(row);
    $("attribution-rows").innerHTML = rows.map((item) => {
      const active = item === row;
      const pick = item.window === "full" ? "full" : item.end;
      const contributions = attributed(item) ? [
        signed(item.capital_effect_bp, 1), signed(item.rwa_effect_bp, 1), signed(item.net_recalculated_bp, 1),
      ] : ["—", "—", "—"];
      const marker = item.status === "source_exception" ? " *" : "";
      return '<tr' + (active ? ' class="active-comparison"' : "") + '><th scope="row"><button type="button" data-period="' +
        pick + '" aria-pressed="' + active + '">' + years(item) + marker + "</button></th><td>" +
        pct(item.car_start_pct) + " → " + pct(item.car_end_pct) + " (" + bp(item.net_published_bp) + ")" +
        "</td><td>" + contributions.join("</td><td>") + "</td><td>" + sourceLink(item, "start") +
        " · " + sourceLink(item, "end") + "</td></tr>";
    }).join("");
  }

  bank.innerHTML = banks.map((name) => option(name, name)).join("");
  bank.value = banks.includes("VPBank") ? "VPBank" : banks[0];
  const yearsForOptions = attribution.filter((row) => row.bank === bank.value && row.scope === scope.value);
  period.innerHTML = yearsForOptions.map((row) => option(row.window === "full" ? "full" : row.end, years(row))).join("");

  function selectBank() {
    period.value = "full";
    renderCards();
    renderSelection();
  }

  scope.addEventListener("change", selectBank);
  bank.addEventListener("change", selectBank);
  period.addEventListener("change", renderSelection);
  $("attribution-cards").addEventListener("click", (event) => {
    const picked = event.target.closest("button[data-bank]");
    if (!picked) return;
    bank.value = picked.dataset.bank;
    selectBank();
    $("attribution-cards").querySelector("[aria-pressed=true]")?.focus();
  });
  $("attribution-rows").addEventListener("click", (event) => {
    const picked = event.target.closest("button[data-period]");
    if (!picked) return;
    period.value = picked.dataset.period;
    renderSelection();
    $("attribution-rows").querySelector("[aria-pressed=true]")?.focus();
  });
  const featured = attribution.find((row) => row.bank === "Techcombank" &&
    row.scope === "consolidated" && row.start === "2024-12-31" && row.end === "2025-12-31");
  const creditShare = Number(featured.credit_rwa_change_vnd_bn) / Number(featured.total_rwa_change_vnd_bn) * 100;
  $("hero-capital").textContent = number(featured.capital_growth_pct, 1) + "%";
  $("hero-finding").textContent = "RWA tăng " + number(featured.rwa_growth_pct, 1) +
    "%. Rủi ro tín dụng chiếm " + number(creditShare, 1) + "% phần RWA tăng thêm.";
  $("hero-car").textContent = pct(featured.car_start_pct) + " → " + pct(featured.car_end_pct);
  $("hero-delta").textContent = signed(featured.net_published_bp) + " điểm cơ bản";
  $("hero-source").href = featured.end_pdf + "#page=" + featured.end_pages.split("–")[0];
  const comparisons = [["Vốn tự có", featured.capital_growth_pct], ["Tổng RWA", featured.rwa_growth_pct]];
  const axisMax = Math.ceil(Math.max(...comparisons.map(([, value]) => Number(value))) / 10) * 10;
  $("hero-plot").innerHTML = comparisons.map(([label, value]) =>
    '<div class="hero-bar"><span>' + label + '</span><strong>' + growth(value) +
    '</strong><div aria-hidden="true"><i style="width:' + Number(value) / axisMax * 100 + '%"></i></div></div>'
  ).join("") + '<div class="hero-scale" aria-hidden="true"><span>0%</span><span>' + axisMax + '%</span></div>';
  $("hero-detail").addEventListener("click", () => {
    scope.value = featured.scope;
    bank.value = featured.bank;
    period.value = featured.end;
    renderCards();
    renderSelection();
  });
  selectBank();
})();
