"""The public, read-only snapshot, and the hygiene scan it must pass before anything is written to its folder."""

from __future__ import annotations

import csv
import io
import json
import re
from pathlib import Path
from typing import Any

from meridian import paths
from meridian.core.approvals import Identity
from meridian.stages import s23_pipeline
from meridian.stages.index import function, get

STATIC = Path(__file__).parent / "static"
PATTERNS = {
    "a private file name": r"\bprivate-[a-z]+|\bHANDOFF\.md",
    "a credential": r"\bsk-[A-Za-z0-9_-]{16,}|\bAKIA[0-9A-Z]{16}\b|\bgh[pousr]_[A-Za-z0-9]{20,}"
                    r"|-----BEGIN [A-Z ]*PRIVATE KEY|\bxox[abp]-[0-9A-Za-z-]{10,}",
    "an unsupported experience claim": r"\b(?:I|we) (?:managed|led|grew|saved|increased revenue)\b"
                                       r"|\bour (?:real )?customers (?:saw|saved)\b|\bin production at\b",
    "a personal path or address": r"[A-Z]:\\\\?Users\\|/home/\w+/|[\w.+-]+@(?!example\.)[\w-]+\.(?:com|org|net|io)\b",
}
BARE = re.compile(r"\bunverified\b(?! \(assumption\))", re.IGNORECASE)
CHECKS = sorted([*PATTERNS, "an unverified figure"])


def _bare_unverified(x: Any) -> bool:
    """True if "unverified" appears without the note "assumption", which marks a made-up planning input (D-75)."""
    if isinstance(x, str):
        return bool(BARE.search(x))
    if isinstance(x, dict):
        noted = x.get("status") == "unverified" and x.get("note") == "assumption"
        return any(_bare_unverified(v) for k, v in x.items() if not (noted and k == "status"))
    return isinstance(x, list) and any(map(_bare_unverified, x))


def scan(files: dict[str, str]) -> list[str]:
    problems = []
    for name, text in files.items():
        for what, pattern in PATTERNS.items():
            hit = re.search(pattern, text, re.IGNORECASE if "claim" in what else 0)
            if hit:
                problems.append(f"{name} contains {what}: {hit.group(0)[:40]!r}")
        if _bare_unverified(json.loads(text) if name.endswith(".json") else text):
            problems.append(f"{name} contains an unverified figure without the note 'assumption'")
        if name.endswith(".html"):
            if "synthetic data" not in text and "invent" not in text and "made-up" not in text:
                problems.append(f"{name} does not say its data is synthetic")
            if "<form" in text:
                problems.append(f"{name} contains a form; the snapshot is read-only")
    return problems


def _csv(rows: list[dict[str, Any]], fields: list[str]) -> str:
    buf = io.StringIO()
    w = csv.DictWriter(buf, fields, extrasaction="ignore", lineterminator="\n")
    w.writeheader()
    for r in rows:
        # A leading formula sign would run in a spreadsheet, so text cells never start with one.
        w.writerow({k: f"'{v}" if isinstance(v, str) and v[:1] in "=+-@" else v for k, v in r.items()})
    return buf.getvalue()


def build_28(db_path: Path | None = None) -> dict[str, str]:
    """Operations: the four views, and a few cases of each kind."""
    from meridian.stages import s28_export, s28_pipeline
    from meridian.stages.s28_config import config
    from meridian.web.pages28 import LANGS, OperationsSite
    site, reports, exports = OperationsSite(static=True), paths.reports(28), paths.exports(28)
    office = s28_pipeline.open_office(db_path)
    try:
        if not s28_pipeline.has_run(office.db) or not (exports / "manifest.json").exists():
            raise FileNotFoundError("run `python -m meridian demo` first")
        r = {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in sorted(reports.glob("*.json"))}
        ds = json.loads((exports / "decisions.json").read_text(encoding="utf-8"))["records"]
        who = {x: Identity("svc-snapshot", "Snapshot", "service", x) for x in config()["divisions"]}
        rows = {x: [{**c, "state": office.store.state(c)} for c in office.store.cases(x)] for x in who}
        papers = [{**c, **office.invoices.view(who["t-etec"], c["case_id"])} for c in rows["t-etec"]]
        c = r["comparisons"]
        files = {"index.html": site.home(ds, c, r["surge"], r["first_path"]),
                 "payments.html": site.payments(rows["t-fins"], r["first_path"]),
                 "loyalty.html": site.loyalty(rows["t-hosp"], c["loyalty"]),
                 "stock.html": site.stock(c["demand"], c["stock"], config()["stock"]),
                 "invoices.html": site.invoices(papers, c["invoices"])}
        for x in rows["t-fins"]:
            files[f"case-{x['case_id']}.html"] = site.payment(office.payments.view(who["t-fins"], x["case_id"]))
            theirs = Identity("svc-customer", "Customer", "customer", "t-fins", x["customer_id"])
            for lang in LANGS:
                files[f"customer-{lang}.html"] = site.appeal(office.payments.view(theirs, x["case_id"]), lang)
        for x in rows["t-hosp"]:
            files[f"case-{x['case_id']}.html"] = site.credit(office.loyalty.view(who["t-hosp"], x["case_id"]))
        for x in papers:
            files[f"case-{x['case_id']}.html"] = site.invoice(x)
    finally:
        office.close()
    for name in ("app.css", "app.js"):
        files[name] = (STATIC / name).read_text(encoding="utf-8")
    for name in (*(f"{x}.json" for x in s28_export.RECORDS), "manifest.json"):
        files[f"data/{name}"] = (exports / name).read_text(encoding="utf-8")
    return files


def write(db_path: Path | None = None, stage: int = 28) -> list[str]:
    """Scan first, then write. If anything is found, no file is written."""
    try:
        files = function(get(stage).snapshot)(db_path)
    except FileNotFoundError as exc:
        return [str(exc)]
    problems = scan(files)
    if problems:
        return problems
    out = paths.snapshot(stage)
    for old in (p for p in out.rglob("*") if p.is_file()):
        old.unlink()
    for name, text in files.items():
        p = out / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8", newline="\n")
    s23_pipeline.write_json(paths.reports(stage) / "hygiene_scan.json",
                            {"files_scanned": len(files), "patterns": CHECKS, "problems": problems,
                             "command": "python -m meridian export"})
    return []
