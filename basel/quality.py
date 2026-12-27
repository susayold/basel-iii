"""Full-file checks before any calculation. Never upload borrower data."""

import csv
import re
from dataclasses import fields
from collections import defaultdict
from datetime import date
from .engine import Exposure, CCF, CLASSES, BILLION

FIELDS = [f.name for f in fields(Exposure) if f.name != "unavailable_reason"]
META = [
    "as_of",
    "currency",
    "book_scope",
    "credit_status",
    "financial_status",
    "reason",
]
HEADER = FIELDS + META
FIN = ["revenue", "assets", "borrowings", "equity"]
OPTIONAL = FIN + ["appraisal", "repayment_source"]
TEXT = {"facility_id", "obligor_id", "segment", "commitment", "repayment_source"}
ERRORS = [
    "period",
    "line",
    "facility_id",
    "field",
    "value",
    "code",
    "severity",
    "action",
]


def record(e, day):
    state = "na"
    if e.segment == "corporate":
        state = "complete" if e.equity is not None else "confirmed_unavailable"
    return dict(
        {k: getattr(e, k) for k in FIELDS},
        as_of=day,
        currency="VND",
        book_scope="full_retail_pool",
        credit_status="performing",
        financial_status=state,
        reason=e.unavailable_reason,
    )


def safe(value):
    return (
        "'" + value
        if isinstance(value, str) and value.lstrip().startswith(("=", "+", "-", "@"))
        else value
    )


class Audit:
    def __init__(self):
        self.issues = []
        self.totals = {}
        self.days = {}
        self.meta = {}
        self.lines = {}

    @property
    def blocked(self):
        return any(x["severity"] == "BLOCK" for x in self.issues)

    def issue(self, period, line, fid, field, value, code, action, severity="BLOCK"):
        self.issues.append(
            dict(zip(ERRORS, [period, line, fid, field, value, code, severity, action]))
        )

    def save(self, folder):
        with (folder / "exceptions.csv").open(
            "w", encoding="utf-8-sig", newline=""
        ) as f:
            w = csv.writer(f)
            w.writerow(ERRORS)
            for issue in self.issues:
                w.writerow([safe(issue[k]) for k in ERRORS])

    def read(self, path, period):
        with path.open(encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f, strict=True)
            if reader.fieldnames != HEADER:
                self.issue(
                    period,
                    1,
                    "",
                    "header",
                    ",".join(reader.fieldnames or []),
                    "HEADER",
                    "Use v2 template and declare status, dates and scope explicitly",
                )
                return []
            return self.check(list(reader), period)

    def check(self, records, period):
        rows, seen, dates = [], set(), set()
        pool_known = True
        for n, raw in enumerate(records, 2):
            if None in raw or None in raw.values():
                self.issue(
                    period,
                    n,
                    "",
                    "record",
                    "",
                    "WIDTH",
                    "Check delimiters and column count",
                )
                pool_known = False
                continue
            r = {k: str(v).strip() for k, v in raw.items()}
            fid = r["facility_id"]
            size = len(self.issues)

            def fail(k, code, hint):
                self.issue(period, n, fid, k, r.get(k, ""), code, hint)

            for k in ("facility_id", "obligor_id"):
                if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.:-]{0,63}", r[k]):
                    fail(k, "ID", "Use a stable 1–64 character pseudonymous ID")
                elif re.match(r"^(NEW|PLAN[123])-", r[k]):
                    fail(k, "RESERVED", "Rename ID reserved for simulated loans")
            if fid and fid in seen:
                fail(
                    "facility_id",
                    "DUPLICATE",
                    "Resolve duplicate facility in this snapshot",
                )
            seen.add(fid)
            try:
                if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", r["as_of"]):
                    raise ValueError
                dates.add(date.fromisoformat(r["as_of"]).isoformat())
            except ValueError:
                fail("as_of", "DATE", "Use a valid YYYY-MM-DD date")
            for k, val in [
                ("currency", "VND"),
                ("book_scope", "full_retail_pool"),
                ("credit_status", "performing"),
            ]:
                if r[k] != val:
                    fail(k, "SCOPE", "Only supported with verified " + val)
            seg = r["segment"]
            if seg not in CLASSES:
                fail("segment", "CLASS", "Choose corporate, residential, retail or sme")
            if r["commitment"] not in CCF:
                fail("commitment", "CCF", "Classify commitment using dictionary")
            status = r["financial_status"]
            if seg == "corporate":
                if status == "complete":
                    for k in FIN:
                        if not r[k]:
                            fail(k, "MISSING_FIN", "Complete all four financial fields")
                elif status == "confirmed_unavailable":
                    if any(r[k] for k in FIN) or not r["reason"]:
                        fail(
                            "reason",
                            "EVIDENCE",
                            "Confirm absence, exclude new firms and document reason",
                        )
                else:
                    fail(
                        "financial_status",
                        "UNRESOLVED",
                        "Resolve pending or incomplete statements before scoring",
                    )
            elif status != "na":
                fail(
                    "financial_status", "STATUS", "Use na outside the corporate matrix"
                )
            args = {}
            for k in FIELDS:
                x = r[k]
                if k in OPTIONAL and not x:
                    args[k] = None
                elif k in TEXT:
                    args[k] = x
                elif not re.fullmatch(r"-?[0-9]{1,18}", x) or (
                    k != "equity" and int(x) < 0
                ):
                    fail(k, "AMOUNT", "Supply integer VND, nonnegative except equity")
                else:
                    args[k] = int(x)
            if "undrawn" in args and bool(args["undrawn"]) != (
                r["commitment"] != "none"
            ):
                fail("undrawn", "COMMITMENT", "Reconcile off-balance amount and type")
            if seg != "residential" and (r["appraisal"] or r["repayment_source"]):
                fail(
                    "appraisal",
                    "INAPPLICABLE",
                    "Remove housing inputs outside residential",
                )
            if seg != "corporate" and any(r[k] for k in FIN):
                fail(
                    "financial_status",
                    "INAPPLICABLE",
                    "Remove corporate inputs outside corporate matrix",
                )
            if seg == "residential":
                if not args.get("appraisal"):
                    fail("appraisal", "VALUE", "Provide a positive verified appraisal")
                if r["repayment_source"] not in ("from_property", "outside_property"):
                    fail("repayment_source", "SOURCE", "Classify repayment source")
            if "assets" in args and args["assets"] == 0:
                fail("assets", "ASSETS", "Require positive total assets")
            if len(self.issues) == size:
                try:
                    e = Exposure(
                        **args,
                        unavailable_reason=(
                            r["reason"] if status == "confirmed_unavailable" else ""
                        )
                    )
                    rows.append(e)
                    self.lines[period, fid] = n
                    self.meta[period, fid] = {k: r[k] for k in META}
                except ValueError as err:
                    fail("segment", "INVALID", str(err))
            if len(self.issues) > size and (
                seg not in CLASSES or seg == "retail" or fid == ""
            ):
                pool_known = False
        if not records or len(dates) != 1:
            self.issue(
                period,
                0,
                "",
                "as_of",
                ",".join(sorted(dates)),
                "PERIOD",
                "Require one date per nonempty snapshot",
            )
        else:
            self.days[period] = next(iter(dates))
        retail = defaultdict(int)
        other = set()
        for e in rows:
            if e.segment == "retail":
                retail[e.obligor_id] += e.nominal
            else:
                other.add(e.obligor_id)
        pool = sum(retail.values())
        for e in rows:
            if e.segment != "retail":
                continue
            oid = e.obligor_id
            if (
                oid in other
                or retail[oid] == 0
                or retail[oid] > 8 * BILLION
                or (pool_known and retail[oid] * 500 > pool)
            ):
                self.issue(
                    period,
                    self.lines[period, e.facility_id],
                    e.facility_id,
                    "obligor_id",
                    oid,
                    "POOL",
                    "Review mixed classes, aggregate pre-CCF amount and retail share",
                )
        self.totals[period] = {
            "read": len(records),
            "parsed": len(rows),
            "principal": sum(e.principal for e in rows),
        }
        return rows

    def reconcile(self, before, after, base_date):
        if len(self.days) == 2:
            if (
                self.days["before"] >= self.days["after"]
                or self.days["after"] != base_date
            ):
                self.issue(
                    "after",
                    0,
                    "",
                    "as_of",
                    self.days["after"],
                    "ALIGN",
                    "Order snapshots and align base_date with closing snapshot",
                )
        old = {e.facility_id: e for e in before}
        for e in after:
            f = e.facility_id
            if f not in old:
                continue
            x = old[f]
            if x.obligor_id != e.obligor_id:
                self.issue(
                    "after",
                    self.lines["after", f],
                    f,
                    "obligor_id",
                    e.obligor_id,
                    "REUSED",
                    "Check identity across periods",
                )
            if x.segment != e.segment or abs(e.principal - x.principal) * 2 > max(
                1, x.principal
            ):
                self.issue(
                    "after",
                    self.lines["after", f],
                    f,
                    "principal",
                    e.principal,
                    "CHANGE",
                    "Review segment or >50% balance movement",
                    "REVIEW",
                )

    def export(self, period, rows):
        for e in rows:
            yield {
                **{k: getattr(e, k) for k in FIELDS},
                **{k: safe(v) for k, v in self.meta[period, e.facility_id].items()},
            }
