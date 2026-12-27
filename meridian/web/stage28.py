"""Routes for operations: `/api/v1/stage28/...` and the pages under `/operations`. The rules live in the stage files."""

from __future__ import annotations

import json
import re
from typing import TYPE_CHECKING, Any

from meridian import paths
from meridian.core import evidence
from meridian.core.approvals import Identity, require_role, require_tenant
from meridian.stages import s28_surge
from meridian.stages.s23_cases import InvalidRequest, NotFound
from meridian.stages.s28_config import COMO, ETEC, FINS, HOSP, config
from meridian.stages.s28_pipeline import Office
from meridian.web.pages28 import LANGS, OperationsSite

if TYPE_CHECKING:
    from meridian.web.server import App

PREFIX = "/operations"
CASE = r"(CASE-\d{6})"
SITE = OperationsSite()
STAFF = ("analyst", "reviewer", "operator", "risk_officer", "product", "service", "engineering_lead",
         "model_risk_officer", "audit_lead", "committee")
PAYMENT = {"appeal": ("action_key", "claim", "claimed_minor", "reason"),
           "review": ("action_key", "outcome", "reason"), "approve-payment": ("action_key", "payload_hash"),
           "pay": ("action_key", "amount_minor"), "refresh": ()}
LOYALTY = {"request-replay": ("action_key",), "approve-replay": ("action_key",)}
INVOICE = {"decide": ("action_key", "outcome", "reason")}
ACTIONS = "|".join([*PAYMENT, *LOYALTY, *INVOICE])


def attach(app: App) -> None:
    app.office = Office(app.db, app.desk.provider)


def site(app: App) -> OperationsSite:
    return SITE


def lands(who: Identity) -> bool:
    """Commerce has no other page. In Enterprise Technology the planner has its own people, who start there."""
    return who.tenant == COMO or (who.tenant == ETEC and who.role in ("analyst", "reviewer"))


def report(name: str, folder: str = "reports") -> Any:
    path = (paths.reports(28) if folder == "reports" else paths.exports(28)) / f"{name}.json"
    if not path.exists():
        raise NotFound("The Stage 28 reports are missing. Run `python -m meridian demo` first.")
    return json.loads(path.read_text(encoding="utf-8"))


def fields(body: dict[str, Any], need: tuple[str, ...], extra: tuple[str, ...] = ()) -> dict[str, Any]:
    missing, unknown = [k for k in need if k not in body], sorted(set(body) - set(need) - set(extra))
    if missing or unknown:
        raise InvalidRequest("; ".join([f"missing {k}" for k in missing] + [f"unknown field {k}" for k in unknown]))
    for k, v in body.items():
        if not k.endswith("_minor") and k != "hours" and (not isinstance(v, str) or not 1 <= len(v) <= 600):
            raise InvalidRequest(f"{k} must be text")
    return body


def part(app: App, case_id: str) -> Any:
    row = app.db.one("SELECT kind FROM ops_cases WHERE case_id = ?", (case_id,))
    parts = {"payment": app.office.payments, "loyalty": app.office.loyalty, "invoice": app.office.invoices}
    if row is None or row["kind"] not in parts:
        raise NotFound("There is no such case.")
    return parts[row["kind"]]


def view(app: App, who: Identity, case_id: str) -> dict[str, Any]:
    return part(app, case_id).view(who, case_id)


def act(app: App, who: Identity, case_id: str, action: str, body: dict[str, Any]) -> tuple[int, dict[str, Any]]:
    o, name = app.office, action.replace("-", "_")
    if action == "refresh":
        fields(body, ())
        return 201, {"state": "refreshed", **part(app, case_id).refresh(who, case_id)}
    if action in PAYMENT:
        extra = ("corrected_minor",) if action == "review" else ()
        out = getattr(o.payments, name)(who, case_id, **fields(body, PAYMENT[action], extra))
    elif action in LOYALTY:
        out = getattr(o.loyalty, name)(who, case_id, **fields(body, LOYALTY[action]))
    else:
        out = o.invoices.decide(who, case_id, **fields(body, INVOICE[action]))
    return 200 if out["replayed"] else 201, out


def api(app: App, method: str, path: str, query: dict[str, str], body: dict[str, Any], who: Identity) \
        -> tuple[int, dict[str, Any]]:
    m = re.fullmatch(f"/cases/{CASE}(?:/({ACTIONS}))?", path)
    if method == "GET":
        if m and not m[2]:
            return 200, view(app, who, m[1])
        require_role(who, *STAFF)
        if path == "/comparisons":
            return 200, report("comparisons")
        if path == "/surge":
            return 200, s28_surge.all_divisions()
    if method == "POST":
        with app.write_lock:
            if m and m[2]:
                return act(app, who, m[1], m[2], body)
            if path == "/invoices/check":
                require_role(who, "analyst", "reviewer")
                require_tenant(who, ETEC)
                return 200, app.office.invoices.look(fields_text(body))
            if path == "/simulate":  # the demo's clock. A real office has none
                require_role(who, "operator")
                hours = fields(body, ("hours",))["hours"]
                if type(hours) is not int or not 1 <= hours <= 96:
                    raise InvalidRequest("hours must be 1 to 96")
                return 200, {"now": app.office.store.tick(hours * 60), "state": "time moved"}
    raise NotFound("no such address")


def fields_text(body: dict[str, Any]) -> Any:
    if set(body) != {"text"}:
        raise InvalidRequest("send text, and nothing else")
    return body["text"]


def page(app: App, path: str, query: dict[str, str], who: Identity) -> str:
    st = app.office.store
    if m := re.fullmatch(f"/operations/appeal/({'|'.join(LANGS)})/{CASE}", path):
        require_role(who, "customer")
        return SITE.appeal(app.office.payments.view(who, m[2]), m[1])
    require_role(who, *STAFF)
    if m := re.fullmatch(f"/operations/case/{CASE}", path):
        v = view(app, who, m[1])
        return {FINS: SITE.payment, HOSP: SITE.credit, ETEC: SITE.invoice}[v["tenant"]](v, who)
    if path == "/operations":
        now = st.now()
        stale = frozenset(e["evidence_id"] for e in evidence.all_records(app.db, "EV-28")
                          if not evidence.is_current(e, now))
        return SITE.home(report("decisions", "exports")["records"], report("comparisons"), report("surge"),
                         report("first_path"), who, stale)
    own = {"/operations/payments": FINS, "/operations/loyalty": HOSP, "/operations/stock": COMO,
           "/operations/invoices": ETEC}
    if path not in own:
        raise NotFound("There is no page at this address.")
    require_tenant(who, own[path])
    rows = [{**c, "state": st.state(c)} for c in st.cases(own[path])]
    if path == "/operations/payments":
        return SITE.payments(rows, report("first_path"), who)
    if path == "/operations/loyalty":
        return SITE.loyalty(rows, report("comparisons")["loyalty"], who)
    if path == "/operations/stock":
        c = report("comparisons")
        return SITE.stock(c["demand"], c["stock"], config()["stock"], who)
    return SITE.invoices([{**c, **app.office.invoices.view(who, c["case_id"])} for c in rows],
                         report("comparisons")["invoices"], who)
