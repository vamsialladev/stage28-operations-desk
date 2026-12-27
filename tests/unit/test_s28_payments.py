"""Correcting a refund that was already paid. In some tests something else changes between the check and the write."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor

import pytest

from meridian.core.approvals import Identity, RoleViolation, SeparationViolation, TenantViolation
from meridian.core.events import ActionKeyConflict
from meridian.stages.s23_cases import InvalidRequest, InvalidState, NotFound
from meridian.stages.s23_config import identify
from meridian.stages.s24_desk import SimulatedCrash, WritesPaused
from meridian.stages.s28_inputs import involved, load
from meridian.stages.s28_pipeline import FIRST_CASE as CASE
from meridian.stages.s28_pipeline import open_office, people
from meridian.stages.s28_scenarios import ruled
from meridian.stages.s28_store import StaleData

P = people()


@pytest.fixture
def office(tmp_path):
    o = open_office(tmp_path / "t.db")
    yield o
    o.close()


@pytest.fixture
def second(tmp_path, office):
    """Another worker with its own connection to the same files."""
    o = open_office(tmp_path / "t.db")
    yield o
    o.close()


def approve(o, due, who="risk", key="t:yes"):
    return o.payments.approve_payment(P[who], CASE, key, due["payload_hash"])


def pay(o, due, who="operator", **changed):
    a = {"action_key": due["action_key"], "amount_minor": due["amount_minor"], **changed}
    return o.payments.pay(P[who], CASE, **a)


def receipts(o):
    return o.provider.receipts("t-fins")


def changed_records():
    """The same exports, but Stage 24's receipt now names another account."""
    up = load()
    up["receipts"] = [{**r, "account_ref": "ACC-CHANGED"} if r["case_id"] == CASE else r for r in up["receipts"]]
    return up


def test_corrected_payment_adds_up_and_the_first_entry_stays(office):
    due = ruled(office)
    first = office.payments.view(P["reviewer"], CASE)["entries"][0]
    assert (due["amount_minor"], due["action_key"]) == (1500, "correction:CASE-000002:1")
    approve(office, due)
    v = pay(office, due)
    assert [e["amount_minor"] for e in v["entries"]] == [-149000, 149000, -150500]
    assert v["entries"][0] == first and {e["refers_to"] for e in v["entries"][1:]} == {first["entry_id"]}
    assert v["balance"] == {"booked_minor": -150500, "paid_minor": 150500, "difference_minor": 0}
    for sql in ("UPDATE s28_corrections SET amount_minor = 1", "DELETE FROM s28_corrections"):
        with pytest.raises(Exception, match="append-only"):
            office.db.conn.execute(sql)


def test_reviewer_took_no_part(office):
    office.payments.bring_in(CASE)
    office.payments.appeal(P["customer"], CASE, "t:a", "bank_fee", 1500, "My bank charged a fee")
    earlier = involved(office.store.latest(CASE)["body"])
    assert "u-reviewer-2" in earlier
    for user in sorted(earlier):
        with pytest.raises(SeparationViolation):
            office.payments.review(Identity(user, "Same person", "reviewer", "t-fins"), CASE, f"t:{user}", "correct",
                                   "I was part of this", 150500)
    assert office.store.state(office.store.cases("t-fins")[0]) == "appealed"


def test_the_person_who_set_the_amount_cannot_release_the_money(office):
    due = ruled(office)
    with pytest.raises(SeparationViolation):
        approve(office, due, "reviewer")
    with pytest.raises(RoleViolation):
        approve(office, due, "operator")
    with pytest.raises(InvalidState, match="approv"):
        pay(office, due)
    assert office.provider.refund_calls == 0


def test_duplicate_correction_pays_once(office, second):
    due = ruled(office)
    approve(office, due)
    with ThreadPoolExecutor(4) as pool:
        out = list(pool.map(lambda o: pay(o, due), [office, second, office, second]))
    assert sum(not x["replayed"] for x in out) == 1
    assert len(receipts(office)) == 1 and office.db.count("s28_corrections") == 2
    assert pay(second, due)["replayed"] and len({x["event"]["event_id"] for x in out}) == 1


def test_same_key_other_amount_refused(office):
    due = ruled(office)
    approve(office, due)
    with pytest.raises(ActionKeyConflict):
        pay(office, due, amount_minor=1501)
    with pytest.raises(ActionKeyConflict):
        pay(office, due, action_key="correction:CASE-000002:2")
    pay(office, due)
    with pytest.raises(ActionKeyConflict):
        pay(office, due, amount_minor=1501)
    assert [r["amount_minor"] for r in receipts(office)] == [1500]


def test_appeal_after_records_change_between_check_and_write(office, second):
    """The records change after the check and before the payment. Nothing is sent, and there is a way forward."""
    due = ruled(office)
    approve(office, due)
    second.payments.upstream = changed_records

    def change(point):
        if point == "after_intent":
            office.payments.fault = lambda p: None
            second.payments.refresh(P["analyst"], CASE)
    office.payments.fault = change
    with pytest.raises((InvalidState, ActionKeyConflict)):
        pay(office, due)
    assert office.provider.refund_calls == 0 and office.db.count("s28_corrections") == 0
    now = office.payments.view(P["risk"], CASE)["payment"]
    with pytest.raises(StaleData, match="look again"):
        approve(office, now, key="t:yes2")
    office.payments.review(P["reviewer"], CASE, "t:again", "correct", "Checked the new records", 150500)
    now = office.payments.view(P["risk"], CASE)["payment"]
    assert now["account_ref"] == "ACC-CHANGED"
    approve(office, now, key="t:yes3")
    assert pay(office, now)["state"] == "corrected" and len(receipts(office)) == 1


def test_crash_after_the_provider_paid_is_booked_from_the_receipt(office, second):
    due = ruled(office)
    approve(office, due)

    def crash(point):
        if point == "after_provider":
            raise SimulatedCrash(point)
    office.payments.fault = crash
    with pytest.raises(SimulatedCrash):
        pay(office, due)
    assert len(receipts(office)) == 1 and office.db.count("s28_corrections") == 0
    second.store.clock.tick(60 * 72)  # the approval and the reading are long over, but the money has left
    v = pay(second, due)
    assert v["event"]["payload"]["source"] == "receipt_after_crash" and second.provider.refund_calls == 1
    assert v["balance"]["difference_minor"] == 0


def test_no_new_ruling_while_the_provider_may_have_paid(office):
    due = ruled(office)
    approve(office, due)
    office.payments.fault = lambda p: office.provider.switch(False) if p == "after_intent" else None
    with pytest.raises(WritesPaused):
        pay(office, due)
    with pytest.raises(InvalidState):
        office.payments.review(P["reviewer"], CASE, "t:3", "correct", "A second look at it", 150600)
    for again in (lambda: approve(office, due, key="t:2"), lambda: pay(office, due)):
        with pytest.raises(WritesPaused):
            again()
    office.payments.fault = lambda p: None
    office.provider.switch(True)
    assert pay(office, due)["state"] == "corrected" and len(receipts(office)) == 1


def test_stale_data_blocks_action_then_recovers(office):
    """47 hours 59 minutes is fresh enough and 48 hours is not. The old reading is kept."""
    due = ruled(office)
    snap = office.store.latest(CASE)
    from meridian.core.clock import parse
    left = int((parse(snap["expires_at"]) - parse(office.store.now())).total_seconds() // 60)
    office.store.clock.tick(left - 1)
    office.store.fresh(CASE)
    office.store.clock.tick(1)
    with pytest.raises(StaleData):
        approve(office, due)
    office.payments.refresh(P["analyst"], CASE)
    approve(office, due)
    assert office.store.snapshots(CASE)[0] == snap and len(office.store.snapshots(CASE)) == 2


def test_an_approval_runs_out_and_can_be_renewed(office):
    due = ruled(office)
    approve(office, due)
    office.store.clock.tick(36 * 60)
    with pytest.raises(InvalidState, match="run out"):
        pay(office, due)
    approve(office, due, key="t:again")
    assert pay(office, due)["state"] == "corrected"


@pytest.mark.parametrize(("limit", "needed"), [(150500, True), (150501, False)])
def test_second_approver_exactly_at_the_limit(office, monkeypatch, limit, needed):
    from meridian.stages.s28_config import config
    monkeypatch.setitem(config()["payments"], "second_approver_from_minor", limit)
    due = ruled(office)
    approve(office, due)
    if needed:
        with pytest.raises(InvalidState):
            pay(office, due)
        with pytest.raises(SeparationViolation):
            approve(office, due, key="t:same-person")
        assert office.provider.refund_calls == 0
    else:
        assert pay(office, due)["state"] == "corrected"


@pytest.mark.parametrize(("right", "said"), [(149000, "larger"), (148999, "larger"), (150501, "claim"), (0, "whole"),
                                             (True, "whole"), (150500.0, "whole")])
def test_rulings_that_are_refused(office, right, said):
    office.payments.bring_in(CASE)
    office.payments.appeal(P["customer"], CASE, "t:a", "bank_fee", 1500, "My bank charged a fee")
    with pytest.raises(InvalidRequest, match=said):
        office.payments.review(P["reviewer"], CASE, "t:r", "correct", "Some good reason", right)


def test_the_same_claim_is_decided_once(office):
    due = ruled(office)
    with pytest.raises(InvalidState, match="still"):
        office.payments.appeal(P["customer"], CASE, "t:b", "bank_fee", 1500, "And another fee please")
    approve(office, due)
    pay(office, due)
    with pytest.raises(InvalidState, match="already been decided"):
        office.payments.appeal(P["customer"], CASE, "t:c", "bank_fee", 1500, "The same fee once more")


def test_kept_result_pays_nothing(office):
    office.payments.bring_in(CASE)
    office.payments.appeal(P["customer"], CASE, "t:a", "bank_fee", 1500, "My bank charged a fee")
    v = office.payments.review(P["reviewer"], CASE, "t:u", "uphold", "The bank says no fee was charged")
    assert v["state"] == "upheld" and v["payment"] is None and v["balance"]["booked_minor"] == -149000


def test_personal_details_are_removed_from_reasons(office):
    """What a customer or a reviewer types is cleaned before it is stored, and a repeat still counts as the same."""
    office.payments.bring_in(CASE)
    typed = ("t:appeal", "bank_fee", 1500, "Write to pat@bakery.test or call 555-0142")
    assert not office.payments.appeal(P["customer"], CASE, *typed)["replayed"]
    assert office.payments.appeal(P["customer"], CASE, *typed)["replayed"]
    office.payments.review(P["reviewer"], CASE, "t:keep", "uphold", "Told pat@bakery.test on 555-0142")
    log = [e["payload"]["reason"] for e in office.store.history(office.store.cases("t-fins")[0])]
    assert log == ["Write to [email removed] or call [number removed]", "Told [email removed] on [number removed]"]


def test_customers_see_their_own_case_and_no_staff_names(office):
    ruled(office)
    mine = office.payments.view(P["customer"], CASE)
    assert mine["answer"] and not {"events", "path", "involved"} & set(mine) and "u-reviewer" not in str(mine)
    with pytest.raises(NotFound):
        office.payments.view(identify("u-cust-1"), CASE)


def test_tenant_isolation(office):
    office.payments.bring_in(CASE)
    for user in ("u-hosp-2", "u-como-1", "u-etec-2", "u-group-audit"):
        with pytest.raises(TenantViolation):
            office.payments.view(identify(user), CASE)
    log = office.db.rows("SELECT user_id FROM ops_refusals ORDER BY refusal_id")
    assert [r["user_id"] for r in log] == ["u-hosp-2", "u-como-1", "u-etec-2", "u-group-audit"]
    case = office.store.cases("t-fins")[0]
    with pytest.raises(TenantViolation):  # an event of one division on the case of another
        office.store.emit({**case, "tenant": "t-hosp"}, "x", "t:x", "replay_approved", "credited", {"points": 1})


def test_shared_schema_with_division_rules(office):
    office.payments.bring_in(CASE)
    case = office.store.cases("t-fins")[0]
    for type_, payload, said in (("replay_approved", {"points": 5}, "may not use"), ("made_up", {}, "dictionary"),
                                 ("appeal_upheld", {}, "needs reason")):
        with pytest.raises(InvalidRequest, match=said):
            office.store.emit(case, "x", "t:x", type_, "x", payload)
    assert office.store.history(case) == []
