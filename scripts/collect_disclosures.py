"""Download official disclosures and build the dated bank-level snapshot."""
import argparse
import csv
import hashlib
from datetime import date
import re
import tempfile
import unicodedata
from decimal import Decimal as D, ROUND_HALF_UP
from io import BytesIO
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "data/bank-disclosures.csv"
URLS = {
    "vpq3": "https://www.vpbank.com.vn/-/media/vpbank-latest/5nha-dau-tu/cong-bo-thong-tin-ty-le-an-toan-von/2026/CBTT-ty-le-an-toan-von-Q3-2026.pdf",
    "vpq2": "https://www.vpbank.com.vn/-/media/vpbank-latest/5nha-dau-tu/cong-bo-thong-tin-ty-le-an-toan-von/2026/CAR-Disclosure-Report-Q2-2026.pdf",
    "vibh1": "https://www.vib.com.vn/storage/file/301026-306baad5-e815-4a80-acd9-ba784a391e40.pdf?fileName=CBTT+30.06.2026_EN.pdf",
    "ctgh1": "https://investor.vietinbank.vn/documents/20126/1812955/Bao%20cao%20Cong%20bo%20thong%20tin%20Ty%20le%20an%20toan%20von%2030.06.2026.pdf.pdf/580cf317-d9f5-9a7f-d334-8d15b2f3bb42?download=true",
    "ctgpro": "https://investor.vietinbank.vn/documents/20126/1905749/20261125%20-%20CTG%20-%20Chao%20ban%20TP%20RCC%20Dot%202.pdf.pdf/30080d0f-f02e-ccde-0ab7-6d53a6090b94?download=true",
    "tcb": "https://techcombank.com/content/dam/techcombank/public-site/documents/nq-604-tcbl-12619-co-dau.pdf"
}
TITLES = {
    "vpq3": "VPBank · Công bố CAR Q3/2026",
    "vpq2": "VPBank · Công bố CAR Q2/2026",
    "vibh1": "VIB · Công bố CAR 30/06/2026",
    "ctgh1": "VietinBank · Công bố CAR 30/06/2026",
    "ctgpro": "VietinBank · Bản cập nhật cáo bạch trái phiếu, 11/2026",
    "tcb": "Techcombank · Hồ sơ chào bán TCBL, 11/2026",
}
# Selected archival tables, including the comparator column where useful.
URLS.update({
    "vp21": "https://www.vpbank.com.vn/-/media/vpbank-latest/5nha-dau-tu/cong-bo-thong-tin-ty-le-an-toan-von/nam-2021/car-disclosure-report-q4-2021.pdf",
    "ctgye21": "https://investor.vietinbank.vn/documents/20126/206875/Vietinbank%2BBC%2B31.12.2021.pdf/d4dca60c-a423-1ade-feb6-f89bbd20bc4b?t=1762573586355",
    "ctgye22": "https://investor.vietinbank.vn/documents/20126/206875/BC%2BCBTT%2BTLATV%2B2022.pdf/b21de080-d291-704a-c13a-14731c91e9e2?t=1762573602600",
    "ctgye23": "https://investor.vietinbank.vn/documents/20126/206875/BC%2BCong%2Bbo%2BTLATV%2B2023_Final.pdf/3ffdb363-4a1c-3995-3b48-ea8e7ed939d9?t=1762573636659",
    "ctgye24": "https://investor.vietinbank.vn/documents/20126/206875/Bao%2Bcao%2BCBTT%2BTLATV%2B31.12.2024.pdf/090e5691-92e1-1bd9-6416-b8cb09f69144?t=1762573641686",
    "ctgye25": "https://investor.vietinbank.vn/documents/20126/0/CBTT+ty+le+an+toan+von+31.12.2025.pdf/40bc76b5-2005-b371-2e46-18ae3e0d941d?t=1778467033969",
    "vp22": "https://www.vpbank.com.vn/-/media/vpbank-latest/5nha-dau-tu/cong-bo-thong-tin-ty-le-an-toan-von/nam-2022/car-disclosures-report-q4-2022.pdf",
    "vp23": "https://www.vpbank.com.vn/-/media/vpbank-latest/5nha-dau-tu/cong-bo-thong-tin-ty-le-an-toan-von/nam-2023/cong-bo-thong-tin-ty-le-an-toan-von-q4-2023.pdf",
    "vp24": "https://www.vpbank.com.vn/-/media/vpbank-latest/5nha-dau-tu/cong-bo-thong-tin-ty-le-an-toan-von/nam-2024/cong-bo-thong-tin-ty-le-an-toan-von-q4-2024.pdf",
    "vp25h1": "https://www.vpbank.com.vn/-/media/vpbank-latest/5nha-dau-tu/cong-bo-thong-tin-ty-le-an-toan-von/2025/cong-bo-thong-tin-ty-le-an-toan-von-quy-2-2025.pdf",
    "tcb21": "https://techcombank.com/content/dam/techcombank/public-site/imported-assets/CAR_Report_for_31122021_daa28aecbd.pdf",
    "tcb22": "https://techcombank.com/content/dam/techcombank/public-site/imported-assets/CAR-DISCLOSURE-REPORT-20221231-for-approval-v2-Copy-26013c942e.pdf",
    "tcb23": "https://techcombank.com/content/dam/techcombank/public-site/documents/car-disclosure-report-1h2024-final.pdf",
    "tcb24": "https://techcombank.com/content/dam/techcombank/public-site/documents/car-disclosure-report-2h2024.pdf",
    "tcb25": "https://techcombank.com/content/dam/techcombank/public-site/documents/car-disclosure-report-2h2025-final.pdf",
    "vib21": "https://www.vib.com.vn/wps/wcm/connect/878bffda-20a1-4a85-ae9f-65da91e644f8/VIB%2BPillar%2B3%2BReport.Final_EN%2B31.12.2021%5B3%5D.pdf?CVID=o3h8t0X&MOD=AJPERES",
    "vib22": "https://www.vib.com.vn/wps/wcm/connect/a2bc53bc-1733-475f-827c-3cb719ba2475/VIB%2BPillar%2B3%2BReport.Final_EN%2B31.12.2022.pdf?CVID=oAAf4hm&MOD=AJPERES",
    "vib23": "https://www.vib.com.vn/wps/wcm/connect/8370c71c-7d8c-4bcf-b755-aadfcd05fc6a/VIB%20Pillar%203%20Report.Final_EN%2030.06.2024.pdf?CVID=pgsxDGn&MOD=AJPERES",
    "ctgpro23": "https://owa.hnx.vn/ftp/cims/2023/10_W4/000000013088156_1._BCB_CTG123018_compressed.pdf",
    "vib25": "https://www.vib.com.vn/storage/file/301026-d79ceeba-9f4b-436f-8555-12d165eb1f0f.pdf?fileName=VIB+Pillar+3+Report.Final_VN+31.12.2025.pdf",
    "vib24cmp": "https://www.vib.com.vn/wps/wcm/connect/ebaa8426-2167-49dc-a88f-d425dfe48758/VIB%2BPillar%2B3%2BReport.Final_EN%2B30.06.2026.pdf?CVID=pL4wXiC&MOD=AJPERES"
}
)
TITLES.update({
    "vp21": "VPBank · Công bố CAR Q4/2021",
    "ctgye21": "VietinBank · Công bố CAR 31/12/2021",
    "ctgye22": "VietinBank · Công bố CAR 31/12/2022",
    "ctgye23": "VietinBank · Công bố CAR 31/12/2023",
    "ctgye24": "VietinBank · Công bố CAR 31/12/2024",
    "ctgye25": "VietinBank · Công bố CAR 31/12/2025",
    "vp22": "VPBank · Công bố CAR Q4/2022",
    "vp23": "VPBank · Công bố CAR Q4/2023",
    "vp24": "VPBank · Công bố CAR Q4/2024",
    "vp25h1": "VPBank · Công bố CAR Q2/2025",
    "tcb21": "Techcombank · Công bố CAR 31/12/2021",
    "tcb22": "Techcombank · Công bố CAR 31/12/2022",
    "tcb23": "Techcombank · Công bố CAR 30/06/2024",
    "tcb24": "Techcombank · Công bố CAR 31/12/2024",
    "tcb25": "Techcombank · Công bố CAR 31/12/2025",
    "vib21": "VIB · Công bố CAR 31/12/2021",
    "vib22": "VIB · Công bố CAR 31/12/2022",
    "vib23": "VIB · Công bố CAR 30/06/2024",
    "vib24cmp": "VIB · Bảng CAR 30/06/2025 và 31/12/2024",
    "ctgpro23": "VietinBank · Cáo bạch niêm yết CTG123018 trên HNX",
    "vib25": "VIB · Công bố CAR 31/12/2025 theo TT41",
})

# Figures transcribed from scanned pages. A changed PDF requires a fresh visual review.
SCAN_SHA = {
    "ctgye21": "0f02b9624325660c6bc9e9508a88746534aa33429bd922905debbfa349f0bba0",
    "ctgye22": "451a6ad340d08684e51d57a16899ef7e0ac08c1e1c719726c4ce9798437c3cc4",
    "ctgye23": "5a373c340ffab85544506bde640e262ed9210ff9bbf4fa43af976094979f965d",
    "ctgye24": "cd45feb5fdd3629172e48f69630bd49fd7f7ed605500da45436374859ee27a80",
    "ctgye25": "d22ca5ab98cced78ea93da634aa2b039299c6852d230c172d020cdc9613b972f",
    "vibh1": "13884188fe083174147f11c8e6fd20aac26177ac16713ed28fc99f44bc87159c",
    "ctgh1": "c494b4ca48924f602e1f804687c53611de25f0ad69536c64a62457fb18c5872b",
    "ctgpro": "c4607a588d5f713e53a2aba2663d329810010148f50c3ea7d7302844f4217ab9",
    "ctgpro23": "a7dc089e64f029b44135ae8671f36ee833272d3757d17847cb770d4f9df7349a",
    "tcb": "d9085471852881f9393c9bb8e1484badf731f40d698ac5a72fb638fadc8e8061",
}
PERIODS = ("2024-12-31", "2025-12-31", "2026-06-30", "2026-09-30")
SEPARATE, CONSOLIDATED = "separate", "consolidated"
COMPONENTS = ("credit", "counterparty", "operational", "market")


PDF_LIMIT = 30 * 1024**2


def fetch(key, cache):
    if cache is not None:
        with (cache / f"{key}.pdf").open("rb") as handle:
            blob = handle.read(PDF_LIMIT + 1)
    else:
        request = Request(URLS[key], headers={"User-Agent": "Mozilla/5.0 (Basel Capital Lab research)"})
        with urlopen(request, timeout=30) as response:
            size = response.headers.get("Content-Length")
            blob = response.read(PDF_LIMIT + 1)
            if size and size.isdigit() and int(size) != len(blob) and len(blob) <= PDF_LIMIT:
                raise ValueError(f"{key}: incomplete PDF download ({len(blob)} of {size} bytes)")
    if not blob.startswith(b"%PDF-") or len(blob) > PDF_LIMIT:
        raise ValueError(f"{key}: expected a PDF under 30 MiB")
    if b"%%EOF" not in blob[-1024:]:
        raise ValueError(f"{key}: incomplete PDF (missing end marker); obtain a complete copy")
    return blob


def normalized(value):
    value = value.casefold().replace("đ", "d")
    return "".join(c for c in unicodedata.normalize("NFKD", value)
                   if not unicodedata.combining(c) and not c.isspace())


def table_row(page, label, columns=4, prefix=False):
    target = normalized(label)
    candidates = []
    for index, line in enumerate(page.splitlines()):
        cells = re.split(r"\s{2,}", line.strip())
        if len(cells) <= columns:
            continue
        head = normalized(" ".join(cells[:-columns]))
        tail = cells[-columns:]
        numeric = all(re.fullmatch(r"[0-9][0-9,]*(?:\.[0-9]+)?%?", cell) for cell in tail)
        if numeric and (head == target or (prefix and head.startswith(target))):
            candidates.append((index, tail))
    if len(candidates) != 1:
        raise ValueError(f"Expected {columns} values in exactly one row for {label!r}: {candidates}")
    index, tail = candidates[0]
    return index, [D(c.replace(",", "").rstrip("%")) for c in tail]


def table_value(page, label, columns=4, prefix=False):
    return table_row(page, label, columns, prefix)[1]


def record(source, sha, bank, period, scope, pages, car, capital=None, total=None,
           parts=None, *, framework="TT41", unit="tỷ VND", method="pdf_text",
           kind="published", car_digits=2, tolerance=D("2"), known_gap=None, known_car=None):
    if parts is None:
        parts = (None,) * 4
    if capital is None:
        recalculated = residual = None
        check = "ratio_only"
    else:
        if total is None:
            total = sum(parts)
        if total <= 0 or not 0 < car < 100 or min(parts) < 0:
            raise ValueError(f"{bank} {period} {scope}: invalid capital data")
        recalculated = (capital / total * 100).quantize(D(10) ** -car_digits, ROUND_HALF_UP)
        residual = total - sum(parts)
        if ((recalculated != car and (recalculated, car) != known_car)
                or (abs(residual) > tolerance and residual != known_gap)):
            raise ValueError(f"{bank} {period} {scope}: CAR or RWA check failed: {recalculated=}, {car=}, {residual=}")
        if recalculated != car:
            check = "car_mismatch"
        else:
            check = "matched_derived" if kind == "derived" else "matched"
        if abs(residual) > tolerance:
            check += "_component_gap"
    row = {
        "bank": bank, "period": period, "scope": scope, "framework": framework,
        "published_car_pct": car, "own_funds_vnd_bn": capital, "total_rwa_vnd_bn": total,
        **{f"{key}_rwa_vnd_bn": value for key, value in zip(COMPONENTS, parts, strict=True)},
        "rwa_total_kind": kind, "recalculated_car_pct": recalculated,
        "rwa_component_gap_vnd_bn": residual, "check": check,
        "source_title": TITLES[source], "source_url": URLS[source], "source_pdf_pages": pages,
        "source_unit": unit, "source_sha256": sha, "extraction": method,
    }
    return row


def year_end(year):
    return f"{year}-12-31"


def june(year):
    return f"{year}-06-30"


VP_VI = ("A Tổng tài sản có rủi ro", "Tài sản có rủi ro Tín dụng",
         "Tài sản có rủi ro Tín dụng đối tác", "Tài sản có rủi ro Hoạt động",
         "Tài sản có rủi ro Thị trường", "C Vốn tự có", "Tỷ lệ an toàn vốn (CAR)")
VP_EN = ("A Total Risk Weighted Assets", "Credit risk weighted assets",
         "Counterparty risk weighted assets", "Operational risk weighted assets",
         "Market risk weighted assets", "C Available Capital", "Capital Adequacy Ratio (CAR)")
VP_TABLES = {
    "vpq3": (6, VP_VI, (PERIODS[3], PERIODS[2]), 2),
    "vpq2": (7, VP_EN, (PERIODS[2], PERIODS[1]), 2),
    "vp21": (7, VP_EN, (year_end(2021), year_end(2020)), 1),
    "vp22": (7, VP_EN, (year_end(2022), year_end(2021)), 2),
    "vp23": (7, VP_VI, (year_end(2023), year_end(2022)), 2),
    # Q4/2024 contains a changed consolidated 2023 comparator. Use the
    # contemporaneous Q4/2023 release and take only the current period here.
    "vp24": (7, VP_VI, (year_end(2024), year_end(2023)), 1),
    "vp25h1": (7, VP_VI, (june(2025), year_end(2024)), 2),
}
TCB_TABLES = {
    "tcb21": (4, 5, (year_end(2021),), "triệu VND"),
    "tcb22": (4, 5, (year_end(2022), june(2022)), "tỷ VND"),
    "tcb23": (5, 5, (june(2024), year_end(2023)), "tỷ VND"),
    "tcb24": (5, 5, (year_end(2024), june(2024)), "tỷ VND"),
    "tcb25": (5, 6, (year_end(2025), june(2025)), "tỷ VND"),
}
VIB_TABLES = {
    "vib21": ((5, 6), (year_end(2021), june(2021))),
    "vib22": ((5, 6), (year_end(2022), june(2022))),
    "vib23": ((6, 7), (june(2024), year_end(2023))),
    "vib24cmp": ((5, 6), (june(2025), year_end(2024))),
    "vib25": ((5, 6), (year_end(2025), june(2025))),
}


def read_pages(blob, page_numbers):
    from pypdf import PdfReader

    pdf = PdfReader(BytesIO(blob))
    return {n: pdf.pages[n - 1].extract_text(extraction_mode="layout") for n in page_numbers}


MONTHS = {
    name: month for month, name in enumerate(
        ("jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"), 1
    )
}


def header_date(cell):
    """Parse a whole date cell, not a date mentioned in narrative text."""
    number = re.fullmatch(r"([0-9]{1,2})/([0-9]{1,2})/([0-9]{4})", cell)
    if number:
        day, month, year = map(int, number.groups())
        return date(year, month, day).isoformat()
    english = re.fullmatch(r"([0-9]{1,2})[ -]+([A-Za-z]+)[ -]+([0-9]{4})", cell)
    if english:
        day, month, year = english.groups()
        month_number = MONTHS.get(month.lower()[:3])
        if month_number:
            return date(int(year), month_number, int(day)).isoformat()
    return None


def require_periods(key, page, periods, *, before_row=None, date_only=False):
    """Check ordered table headers; do not infer dates from other page text."""
    rows = []
    for line in page.splitlines()[:before_row]:
        cells = re.split(r"\s{2,}", line.strip())
        dates = tuple(value for cell in cells if (value := header_date(cell)))
        if dates and (not date_only or len(dates) == len(cells)):
            rows.append(dates)
    if before_row is not None and rows:
        rows = rows[-1:]  # actual data table, not an earlier chart or page title
    if not rows or any(dates != periods for dates in rows):
        message = f"{key}: expected report columns {periods} in order; found {rows or 'none'}"
        raise ValueError(message)


def vpbank(key, blob, sha):
    number, labels, periods, take = VP_TABLES[key]
    page = read_pages(blob, (number,))[number]
    anchor, total = table_row(page, labels[0])
    require_periods(key, page, periods, before_row=anchor)
    values = [total, *(table_value(page, label) for label in labels[1:])]
    for i, (total, credit, ccr, op, market, capital, car) in enumerate(zip(*values, strict=True)):
        if i // 2 < take:
            yield record(key, sha, "VPBank", periods[i // 2], (SEPARATE, CONSOLIDATED)[i % 2],
                         str(number), car, capital, total, (credit, ccr, op, market))


def techcombank(key, blob, sha):
    capital_page, ratio_page, periods, unit = TCB_TABLES[key]
    pages = read_pages(blob, {capital_page, ratio_page})
    count = 2 * len(periods)
    page = pages[ratio_page]
    capital_anchor, capital = table_row(pages[capital_page], "Capital", count)
    credit_anchor, credit_rwa = table_row(page, "A Credit risk weighted assets", count, prefix=True)
    require_periods(key, pages[capital_page], periods, before_row=capital_anchor)
    require_periods(key, page, periods, before_row=credit_anchor)
    metrics = [credit_rwa, *(table_value(page, prefix, count, prefix=True) for prefix in
               ("B Counterparty",
                "C Capital requirement for", "D Capital requirement for",
                "E Total risk-weighted assets", "G CAR"))]
    scale = D(1000) if unit == "triệu VND" else D(1)
    page_range = str(ratio_page) if capital_page == ratio_page else f"{capital_page}–{ratio_page}"
    for i, (funds, credit, ccr, op, market, total, car) in enumerate(zip(capital, *metrics, strict=True)):
        parts = (credit / scale, ccr / scale, op * D("12.5") / scale, market * D("12.5") / scale)
        yield record(key, sha, "Techcombank", periods[i // 2], (SEPARATE, CONSOLIDATED)[i % 2],
                     page_range, car, funds / scale, total / scale, parts, unit=unit,
                     tolerance=D(14) / scale)


def vib_history(key, blob, sha):
    numbers, periods = VIB_TABLES[key]
    pages = read_pages(blob, numbers)
    for page in pages.values():
        require_periods(key, page, periods, date_only=True)
    table = "\n".join(pages.values())
    vi = key == "vib25"
    scopes = re.split(r"^\s*(?:Báo cáo riêng lẻ|Single)(?:\s+-\s+-)?\s*$", table, maxsplit=1, flags=re.M)
    if len(scopes) != 2:
        raise ValueError(f"{key}: could not identify both reporting scopes")
    labels = ("Vốn tự có", "Tổng tài sản có rủi ro", "Tổng tài sản có rủi ro tín dụng",
              "Tổng tài sản có rủi ro tín dụng đối tác", "Vốn yêu cầu cho rủi ro hoạt động",
              "Vốn yêu cầu cho rủi ro thị trường", "Tỷ lệ an toàn vốn") if vi else (
              "Available capital", "Total risk-weighted assets", "Credit risk weighted assets",
              "Counterparty credit risk weighted assets", "Capital requirement for operational risk",
              "Capital requirement for market risk", "CAR")
    for text, scope in zip(scopes, (CONSOLIDATED, SEPARATE), strict=True):
        values = [table_value(text, label, 2) for label in labels]
        for period, (capital, total, credit, ccr, op, market, car) in zip(periods, zip(*values, strict=True), strict=True):
            # The later report rounds the 2025 H1 comparator to whole billions.
            if key == "vib25" and period == june(2025):
                continue
            page_range = str(numbers[0]) if scope == CONSOLIDATED else f"{numbers[0]}–{numbers[1]}"
            exception = key == "vib21" and period == year_end(2021) and scope == SEPARATE
            yield record(key, sha, "VIB", period, scope, page_range, car, capital, total,
                         (credit, ccr, op * D("12.5"), market * D("12.5")), tolerance=D(14),
                         known_gap=D("-488.0") if exception else None,
                         known_car=(D("11.72"), D("11.70")) if exception else None)


def million(value):
    return D(value) / 1000


# Signed CAR disclosures take precedence over bond prospectus comparators.
# PDF column order is separate then consolidated. Sum in millions before
# converting to billions, including the 12.5 factor for capital charges.
CTG_DETAILS = {
    "ctgye21": ("2021-12-31", "4–5", (
        ("8.98", 125897546, 1284748758, 4727388, 7703151, 1358909, None),
        ("9.14", 130296397, 1303010464, 4727388, 7809539, 1581087, None),
    )),
    "ctgye22": ("2022-12-31", "4–5", (
        ("8.90", 141729466, 1468353383, 6422125, 8919352, 439309, None),
        ("8.98", 145073907, 1486797912, 6422125, 9101836, 618308, None),
    )),
    "ctgye23": ("2023-12-31", "4", (
        ("9.28", 166270784, 1646855113, 5552054, 10335716, 821522, 1791872645),
        ("9.31", 169574027, 1669053861, 5552054, 10531107, 1172120, 1820896248),
    )),
    "ctgye24": ("2024-12-31", "4", (
        ("9.49", 194587634, 1883737904, 9121798, 11959190, 570675, None),
        ("9.54", 198343450, 1907732457, 9121798, 12164002, 826809, None),
    )),
    "ctgye25": ("2025-12-31", "4", (
        ("9.86", 231627630, 2175262205, 7172451, 13076615, 334717, None),
        ("9.89", 236195285, 2208014110, 7172451, 13330486, 473301, None),
    )),
    "ctgh1": ("2026-06-30", "4–5", (
        ("10.13", 254458836, 2326694607, 4742254, 13912091, 512510, None),
        ("10.10", 257862304, 2360055516, 4742254, 14168430, 846779, None),
    )),
}


def ctg_detail(key, sha):
    period, pages, figures = CTG_DETAILS[key]
    for scope, (car, capital, credit, ccr, op, market, total) in zip(
        (SEPARATE, CONSOLIDATED), figures, strict=True
    ):
        parts = (million(credit), million(ccr), million(op) * D("12.5"), million(market) * D("12.5"))
        yield record(
            key, sha, "VietinBank", period, scope, pages, D(car), million(capital),
            total=million(total) if total is not None else None, parts=parts,
            unit="triệu VND", method="verified_scan",
            kind="published" if total is not None else "derived", tolerance=D(".014"),
        )


def from_scan(key, sha):
    if sha != SCAN_SHA[key]:
        raise ValueError(f"{key}: scanned PDF changed, review and update page transcription first")
    if key == "vibh1":
        figures = (
            (CONSOLIDATED, "11.8", 55703332, 473967675, 449155059),
            (SEPARATE, "11.6", 55489048, 477978625, 452898135),
        )
        for scope, car, capital, total, credit in figures:
            yield record(key, sha, "VIB", PERIODS[2], scope, "5–6", D(car), million(capital),
                         million(total), (million(credit), million(1960456),
                         million(1722628) * D("12.5"), million(105545) * D("12.5")),
                         framework="TT14", unit="triệu VND", method="verified_scan",
                         car_digits=1, tolerance=D(".014"),
                         known_gap=D("267.8715") if scope == SEPARATE else None)
    elif key in CTG_DETAILS:
        yield from ctg_detail(key, sha)
    else:
        if key == "ctgpro":
            bank, page, periods = "VietinBank", "43", PERIODS[2:]
            figures = ((CONSOLIDATED, ("10.10", "9.99")),
                       (SEPARATE, ("10.13", "9.98")))
        elif key == "ctgpro23":
            bank, page, periods = "VietinBank", "48", (june(2023),)
            figures = ((CONSOLIDATED, ("8.94",)), (SEPARATE, ("8.86",)))
        else:
            bank, page, periods = "Techcombank", "11", PERIODS[:3]
            figures = ((CONSOLIDATED, ("15.40", "14.61", "14.95")),
                       (SEPARATE, ("13.54", "11.97", "12.45")))
        for scope, values in figures:
            for period, car in zip(periods, values, strict=True):
                yield record(key, sha, bank, period, scope, page, D(car), unit="%",
                             method="verified_scan", kind="unavailable")


def collect(cache):
    records = {}
    for key in URLS:
        blob = fetch(key, cache)
        sha = hashlib.sha256(blob).hexdigest()
        if key in VP_TABLES:
            rows = vpbank(key, blob, sha)
        elif key in TCB_TABLES:
            rows = techcombank(key, blob, sha)
        elif key in VIB_TABLES:
            rows = vib_history(key, blob, sha)
        else:
            rows = from_scan(key, sha)
        for row in rows:
            identity = tuple(row[field] for field in ("bank", "period", "scope", "framework"))
            prior = records.get(identity)
            if prior:
                common = (field for field in row if field.endswith("_vnd_bn") or field == "published_car_pct")
                if any(prior[k] != row[k] for k in common if prior[k] is not None and row[k] is not None):
                    raise ValueError(f"Conflicting disclosures for {identity}")
            if prior is None or (prior["check"] == "ratio_only" and row["check"] != "ratio_only"):
                records[identity] = row
    return [records[key] for key in sorted(records)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf-dir", type=Path, help="Read cached source PDFs named by source key")
    parser.add_argument("--output", type=Path, default=OUTPUT)
    args = parser.parse_args()
    rows = collect(args.pdf_dir)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8-sig", newline="", delete=False,
                                     dir=args.output.parent) as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    Path(handle.name).replace(args.output)
    checked = sum(row["check"].startswith("matched") for row in rows)
    print(f"{len(rows)} observations, {checked} reconciled, {len(URLS)} source PDFs")


if __name__ == "__main__":
    main()
