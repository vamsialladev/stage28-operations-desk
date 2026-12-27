"""The first integrated path on the real exports, Stage 24's view of it, the API, and missing exports."""

from __future__ import annotations

import http.client
import json
import shutil
import threading

import pytest
from helpers import copy_db

from meridian import paths
from meridian.core import exports, runs
from meridian.core.db import Database
from meridian.stages import s24_pipeline, s28_pipeline, s28_scenarios
from meridian.stages.s23_config import identify
from meridian.stages.s23_export import verify
from meridian.stages.s24_config import DISPUTE_AGENT
from meridian.stages.s24_recovery import reconcile, recover
from meridian.web import server


def out(run, name, folder="reports"):
    return json.loads((run[1] / folder / "stage-28" / f"{name}.json").read_text(encoding="utf-8"))


def test_first_integrated_path_end_to_end(demo28_run):
    p = demo28_run[0]["payments"]
    assert p["status"] == "complete" and (p["first_minor"], p["difference_minor"], p["corrected_minor"]) == (
        149000, 1500, 150500)
    assert (p["times_sent"], p["replayed"], p["receipts"], p["provider_calls"]) == (5, 4, 1, 1)
    assert {r["who"] for r in p["refused"]} == {"u-reviewer-2", "u-hosp-1"}
    m = out(demo28_run, "manifest", "exports")
    assert [(i["stage"], i["status"]) for i in m["inputs"]] == [(23, "real local export"), (24, "real local export")]
    assert m["fixture_inputs"] == [] and verify(demo28_run[1] / "exports" / "stage-28") == []


def test_corrected_payment_traced_from_appeal_to_balance(demo28_run):
    rows = out(demo28_run, "first_path_trace", "exports")["records"]
    assert [r["step"] for r in rows] == list(range(1, len(rows) + 1)) and {r["stage"] for r in rows} == {23, 24, 28}
    assert [r["ts"] for r in rows] == sorted(r["ts"] for r in rows)
    booked = [r["amount_minor"] for r in rows if r["what"].endswith("_booked")]
    assert booked == [-149000, 149000, -150500] and rows[-1]["what"] == "final_balance"
    assert rows[-1]["amount_minor"] == sum(booked) == -sum(
        r["amount_minor"] for r in rows if r["what"] in ("refund_paid", "difference_paid"))


def test_stage24_accepts_an_approved_correction_and_still_stops_for_a_strange_receipt(demo28_run, tmp_path):
    """Without the shared record, Stage 24 would call the $15 a second refund."""
    desk = s24_pipeline.open_desk(copy_db(demo28_run[2], tmp_path / "x.db"))
    op = identify("u-operator-1")
    try:
        receipts = [r for r in desk.provider.receipts("t-fins") if r["case_id"] == "CASE-000002"]
        assert sorted(r["amount_minor"] for r in receipts) == [1500, 149000]
        assert not any(desk.stop_conditions("t-fins").values())
        got = reconcile(desk, op)
        assert got["missing_from_ledger"] == [] and got["receipts_total_minor"] == got["ledger_total_minor"]
        recover(desk, op)
        assert desk.registry.agent(DISPUTE_AGENT)["status"] == "active"
        p = {"case_id": "CASE-000002", "account_ref": "X", "currency": "USD", "amount_minor": 1500}
        desk.provider.refund(tenant="t-fins", action_key="correction:CASE-000002:9", case_id="CASE-000002", payload=p,
                             payload_hash="0" * 64, approvals=[], policy_version="x", ts=desk.clock.now())
        assert len(desk.stop_conditions("t-fins")["duplicate_effects"]) == 2
        assert reconcile(desk, op)["missing_from_ledger"] == ["correction:CASE-000002:9"]
    finally:
        s24_pipeline.close(desk)


def test_scenarios_22_23_24():
    r = s28_scenarios.run_all()
    assert (r["passed"], r["total"]) == (3, 3), [x["differences"] for x in r["results"]]
    assert all(x["baseline_unchanged"] for x in r["results"])


@pytest.mark.parametrize("damage", ["missing", "changed", "older_scenario"])
def test_invalid_input_and_failed_dependency(demo24_run, tmp_path, monkeypatch, damage):
    """Without good receipts the path is incomplete and says why. No amount is shown, and never a zero."""
    root = tmp_path / "out"
    shutil.copytree(demo24_run[1], root)
    f = root / "exports" / "stage-24" / "receipts.json"
    if damage == "missing":
        f.unlink()
    elif damage == "changed":
        f.write_text(f.read_text(encoding="utf-8").replace("149000", "149001"), encoding="utf-8")
    else:
        m = f.parent / "manifest.json"
        m.write_text(m.read_text(encoding="utf-8").replace("SCN-FY27-BASE", "SCN-FY27-VAAAAAAAA"), encoding="utf-8")
    monkeypatch.setenv("MERIDIAN_OUT", str(root))
    r = s28_pipeline.demo(root / "demo.db")
    assert r["payments"]["status"] == "incomplete" and "Stage 24" in r["payments"]["problems"][0]
    assert not [k for k in r["payments"] if k.endswith("_minor")]
    trace = json.loads((root / "exports/stage-28/first_path_trace.json").read_text(encoding="utf-8"))["records"]
    assert [t["what"] for t in trace] == ["path_incomplete"] and trace[0]["amount_minor"] is None
    assert r["states"]["t-hosp"] and "DEC-280001" not in str(r["manifest"])
    from meridian.web import snapshot
    pages = snapshot.build_28(root / "demo.db")
    assert "incomplete" in pages["index.html"] and "$0.00" not in pages["payments.html"]


def test_demo_runs_once_and_keeps_its_runs(demo28_run, tmp_path):
    db = copy_db(demo28_run[2], tmp_path / "again.db")
    with pytest.raises(RuntimeError, match="already run"):
        s28_pipeline.demo(db)
    d = Database(db)
    assert runs.for_subject(d, "loyalty:posting steps")[0]["attempts"] == 60
    d.close()


def test_fresh_start_leaves_every_case_to_people(demo24_run, demo_run, tmp_path):
    """The live demo in the walkthrough: Stage 24 has paid, and nobody has appealed or decided anything."""
    db = copy_db(demo24_run[2], tmp_path / "fresh.db")
    assert s28_pipeline.fresh(db) == 161
    office = s28_pipeline.open_office(db)
    assert office.db.count("s28_corrections") == office.db.count("s28_credits") == 0
    assert office.store.state(office.store.cases("t-fins")[0]) == "open"
    office.close()
    with pytest.raises(RuntimeError, match="already run"):
        s28_pipeline.fresh(db)
    with pytest.raises(RuntimeError, match="stage 24"):
        s28_pipeline.fresh(copy_db(demo_run[2], tmp_path / "early.db"))


def test_the_documents_match_the_results(demo28_run, monkeypatch):
    from meridian.stages import s28_docs
    monkeypatch.setenv("MERIDIAN_OUT", str(demo28_run[1]))
    for name, text in s28_docs.build().items():
        assert (s28_docs.FOLDER / name).read_text(encoding="utf-8") == text, f"run the docs command: {name}"


def test_exports_never_hold_a_member_number(demo28_run):
    for f in (demo28_run[1] / "exports" / "stage-28").glob("*.json"):
        assert "MC-" not in f.read_text(encoding="utf-8"), f.name


def test_shared_writer_gives_stage24_the_same_bytes(demo24_run, tmp_path, monkeypatch):
    src = demo24_run[1] / "exports" / "stage-24"
    m = json.loads((src / "manifest.json").read_text(encoding="utf-8"))
    monkeypatch.setenv("MERIDIAN_OUT", str(tmp_path))
    records = {f["record_type"]: json.loads((src / f["name"]).read_text(encoding="utf-8"))["records"]
               for f in m["files"]}
    exports.write(24, records, scenario=m, inputs=m["inputs"], data_version=m["data_version"],
                  policy_version=m["policy_version"], rev=m["code_revision"])
    for f in src.glob("*.json"):
        assert (paths.exports(24) / f.name).read_bytes() == f.read_bytes(), f.name


@pytest.fixture
def ask(demo28_run, tmp_path, monkeypatch):
    monkeypatch.setenv("MERIDIAN_OUT", str(demo28_run[1]))
    srv = server.make_server(copy_db(demo28_run[2], tmp_path / "copy.db"))
    threading.Thread(target=srv.serve_forever, daemon=True).start()

    def go(method, path, user, body=None):
        c = http.client.HTTPConnection("127.0.0.1", srv.server_address[1], timeout=20)
        c.request(method, path, json.dumps(body) if body is not None else None,
                  {"X-Meridian-User": user, "Cookie": f"persona={user}", "Content-Type": "application/json"})
        r = c.getresponse()
        raw = r.read().decode("utf-8")
        c.close()
        return r.status, json.loads(raw) if path.startswith("/api") else raw
    yield go
    srv.shutdown()
    srv.server_close()
    app = srv.RequestHandlerClass.app
    app.desk.provider.close()
    app.db.close()


API = "/api/v1/stage28"


def test_api_roles_and_divisions(ask):
    assert ask("GET", f"{API}/cases/CASE-000002", "u-reviewer-1")[1]["state"] == "corrected"
    for path, user, status in ((f"{API}/cases/CASE-000002", "u-hosp-1", 403),
                               (f"{API}/cases/CASE-000002", "u-cust-1", 404),
                               (f"{API}/cases/CASE-280001", "u-analyst-1", 403),
                               (f"{API}/cases/CASE-999999", "u-hosp-1", 404),
                               (f"{API}/cases/CASE-281001", "u-como-1", 404), (f"{API}/comparisons", "u-cust-1", 403),
                               ("/operations/loyalty", "u-etec-1", 403), ("/operations/loyalty", "u-hosp-1", 200),
                               ("/operations/stock", "u-como-1", 200), ("/operations/invoices", "u-etec-2", 200),
                               ("/operations/payments", "u-risk-1", 200), ("/operations", "u-group-audit", 200),
                               ("/operations/nothing", "u-como-1", 404), ("/operations", "u-cust-7", 403),
                               ("/operations/appeal/es/CASE-000002", "u-cust-7", 200),
                               ("/operations/appeal/en/CASE-000002", "u-cust-6", 404)):
        assert ask("GET", path, user)[0] == status, (path, user)


def test_every_kind_of_case_can_be_read_again(ask, demo28_run):
    """48 hours later the page offers the button, the server refuses the decision, and one reading opens it again."""
    db = Database(demo28_run[2])
    last = {r["case_id"]: r["state"] for r in db.rows("SELECT case_id, state FROM ops_events ORDER BY event_id")}
    db.close()
    waiting = {state: next(i for i, s in last.items() if s == state)
               for state in ("replay_requested", "needs_a_person")}
    assert ask("POST", f"{API}/simulate", "u-operator-1", {"hours": 48})[0] == 200
    for state, user, action, body in (
            ("replay_requested", "u-hosp-2", "approve-replay", {}),
            ("needs_a_person", "u-etec-2", "decide", {"outcome": "send_back", "reason": "Please send it again"})):
        case, body = waiting[state], {"action_key": f"t:{state}", **body}
        assert "Read again" in ask("GET", f"/operations/case/{case}", user)[1]
        assert ask("POST", f"{API}/cases/{case}/{action}", user, body)[0] == 409
        assert ask("POST", f"{API}/cases/{case}/refresh", "u-reviewer-1", {})[0] == 403
        assert ask("POST", f"{API}/cases/{case}/refresh", user, {})[0] == 201
        assert "Read again" not in ask("GET", f"/operations/case/{case}", user)[1]
        assert ask("POST", f"{API}/cases/{case}/{action}", user, body)[0] == 201


def test_api_refuses_bad_requests(ask):
    key = "correction:CASE-000002:1"
    for path, user, body, status in (
            ("/cases/CASE-000002/pay", "u-operator-1", {"action_key": key, "amount_minor": 1}, 409),
            ("/cases/CASE-000002/pay", "u-operator-1", {"amount_minor": 1500}, 400),
            ("/cases/CASE-000002/pay", "u-hosp-1", {"action_key": "x", "amount_minor": 1500}, 403),
            ("/cases/CASE-280001/pay", "u-hosp-1", {"action_key": "x", "amount_minor": 1500}, 404),
            ("/cases/CASE-000002/appeal", "u-cust-7",
             {"action_key": "a", "claim": "x", "claimed_minor": 1, "reason": "hello"}, 400),
            ("/invoices/check", "u-etec-1", {"text": "broken"}, 400), ("/invoices/check", "u-etec-1", {"text": 5}, 400),
            ("/invoices/check", "u-hosp-1", {"text": "broken"}, 403), ("/simulate", "u-operator-1", {"hours": 97}, 400),
            ("/simulate", "u-analyst-1", {"hours": 1}, 403)):
        assert ask("POST", API + path, user, body)[0] == status, (path, user, body)
    code, again = ask("POST", f"{API}/cases/CASE-000002/pay", "u-operator-1",
                      {"action_key": "correction:CASE-000002:1", "amount_minor": 1500})
    assert code == 200 and again["replayed"]
