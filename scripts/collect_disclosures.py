"""Download official disclosures and build the dated bank-level snapshot."""
import argparse
import csv
import hashlib
import re
import tempfile
import unicodedata
from decimal import Decimal as D, ROUND_HALF_UP
from io import BytesIO
from pathlib import Path
from urllib.request import Request, urlopen

from pypdf import PdfReader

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
# Figures transcribed from scanned pages. A changed PDF requires a fresh visual review.
SCAN_SHA = {
    "vibh1": "13884188fe083174147f11c8e6fd20aac26177ac16713ed28fc99f44bc87159c",
    "ctgh1": "c494b4ca48924f602e1f804687c53611de25f0ad69536c64a62457fb18c5872b",
    "ctgpro": "c4607a588d5f713e53a2aba2663d329810010148f50c3ea7d7302844f4217ab9",
    "tcb": "d9085471852881f9393c9bb8e1484badf731f40d698ac5a72fb638fadc8e8061",
}
PERIODS = ("2024-12-31", "2025-12-31", "2026-06-30", "2026-09-30")
SEPARATE, CONSOLIDATED = "separate", "consolidated"
COMPONENTS = ("credit", "counterparty", "operational", "market")


def fetch(key, cache):
    if cache is not None:
        return (cache / f"{key}.pdf").read_bytes()
    request = Request(URLS[key], headers={"User-Agent": "Mozilla/5.0 (Basel Capital Lab research)"})
    with urlopen(request, timeout=30) as response:
        blob = response.read(30 * 1024**2 + 1)
    if not blob.startswith(b"%PDF-") or len(blob) > 30 * 1024**2:
        raise ValueError(f"{key}: expected a PDF under 30 MiB")
    return blob


def normalized(value):
    value = value.casefold().replace("đ", "d")
    return "".join(c for c in unicodedata.normalize("NFKD", value)
                   if not unicodedata.combining(c) and not c.isspace())


def table_value(page, label, percent=False):
    target = normalized(label)
    candidates = []
    for line in page.splitlines():
        cells = re.split(r"\s{2,}", line.strip())
        # The layout extractor sometimes divides a label across multiple cells.
        if len(cells) >= 5 and normalized(" ".join(cells[:-4])) == target:
            candidates.append(cells[-4:])
    pattern = r"\d+\.\d+%" if percent else r"\d{1,3}(?:,\d{3})*"
    if len(candidates) != 1 or not all(re.fullmatch(pattern, c) for c in candidates[0]):
        raise ValueError(f"Expected 4 numeric columns in exactly one row for {label!r}: {candidates}")
    return [D(c.replace(",", "").rstrip("%")) for c in candidates[0]]


def record(source, sha, bank, period, scope, pages, car, capital=None, total=None,
           parts=None, *, framework="TT41", unit="tỷ VND", method="pdf_text",
           kind="published", car_digits=2, tolerance=D("2"), known_gap=None):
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
        if recalculated != car or (abs(residual) > tolerance and residual != known_gap):
            raise ValueError(f"{bank} {period} {scope}: CAR or RWA check failed: {recalculated=}, {car=}, {residual=}")
        check = "matched_derived" if kind == "derived" else "matched"
        if abs(residual) > tolerance:
            check = "matched_component_gap"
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


VP_TABLES = {
    "vpq3": (6, ("A Tổng tài sản có rủi ro", "Tài sản có rủi ro Tín dụng",
                 "Tài sản có rủi ro Tín dụng đối tác", "Tài sản có rủi ro Hoạt động",
                 "Tài sản có rủi ro Thị trường", "C Vốn tự có", "Tỷ lệ an toàn vốn (CAR)")),
    "vpq2": (7, ("A Total Risk Weighted Assets", "Credit risk weighted assets",
                 "Counterparty risk weighted assets", "Operational risk weighted assets",
                 "Market risk weighted assets", "C Available Capital", "Capital Adequacy Ratio (CAR)")),
}


def vpbank(key, blob, sha):
    number, labels = VP_TABLES[key]
    page = PdfReader(BytesIO(blob)).pages[number - 1].extract_text(extraction_mode="layout")
    dates = ("30/09/2026", "30/06/2026") if key == "vpq3" else ("30 Jun 2026", "31 Dec 2025")
    if not all(normalized(date) in normalized(page) for date in dates):
        raise ValueError(f"{key}: expected table periods missing")
    values = [table_value(page, label, i == 6) for i, label in enumerate(labels)]
    periods = (PERIODS[3], PERIODS[2]) if key == "vpq3" else (PERIODS[2], PERIODS[1])
    for i, (total, credit, ccr, op, market, capital, car) in enumerate(zip(*values, strict=True)):
        yield record(key, sha, "VPBank", periods[i // 2], (SEPARATE, CONSOLIDATED)[i % 2],
                     str(number), car, capital, total, (credit, ccr, op, market))


def million(value):
    return D(value) / 1000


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
    elif key == "ctgh1":
        figures = (
            (SEPARATE, "10.13", 254458836, 2326694607, 13912091, 512510),
            (CONSOLIDATED, "10.10", 257862304, 2360055516, 14168430, 846779),
        )
        for scope, car, capital, credit, op, market in figures:
            yield record(key, sha, "VietinBank", PERIODS[2], scope, "4–5", D(car), million(capital),
                         parts=(million(credit), million(4742254),
                                million(op) * D("12.5"), million(market) * D("12.5")),
                         unit="triệu VND", method="verified_scan", kind="derived")
    else:
        if key == "ctgpro":
            bank, page, periods = "VietinBank", "43", PERIODS
            figures = ((CONSOLIDATED, ("9.54", "9.91", "10.10", "9.99")),
                       (SEPARATE, ("9.49", "9.87", "10.13", "9.98")))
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
        rows = vpbank(key, blob, sha) if key in VP_TABLES else from_scan(key, sha)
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
    checked = sum(row["check"] != "ratio_only" for row in rows)
    print(f"{len(rows)} observations, {checked} reconciled, {len(URLS)} source PDFs")


if __name__ == "__main__":
    main()
