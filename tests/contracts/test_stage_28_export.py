"""What other projects may rely on. Each small reader uses only the fields it needs."""

from __future__ import annotations

import json

import pytest
from jsonschema import Draft202012Validator

from meridian import paths
from meridian.stages import s28_export


def load(run, name):
    return json.loads((run[1] / "exports" / "stage-28" / f"{name}.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("name", (*s28_export.RECORDS, "manifest"))
def test_stage28_export_schema(demo28_run, name):
    file = paths.CONTRACTS / f"stage-28-{name.replace('_', '-')}.schema.json"
    schema = json.loads(file.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    errors = [f"{list(e.path)}: {e.message}" for e in Draft202012Validator(schema).iter_errors(load(demo28_run, name))]
    assert not errors, errors[:3]


def test_stage21_can_count_outcomes(demo28_run):
    rows = load(demo28_run, "outcome_counts")["records"]
    cases = {d["tenant"]: d["cases"] for d in load(demo28_run, "division_summaries")["records"]}
    assert {t: sum(r["count"] for r in rows if r["tenant"] == t) for t in cases} == cases


def test_stage22_can_follow_a_decision_to_its_evidence(demo28_run):
    have = {e["evidence_id"] for e in load(demo28_run, "evidence")["records"]}
    ds = load(demo28_run, "decisions")["records"]
    assert len(ds) == 4 and all(set(d["evidence_ids"]) <= have and d["dissent"] and d["expiry"] for d in ds)


def test_stage26_gets_loyalty_cases_without_personal_data(demo28_run):
    rows = load(demo28_run, "loyalty_cases")["records"]
    assert len(rows) == 120 and not {"note", "member_on_booking", "member_on_profile"} & set(rows[0])


def test_stages27_and_29_get_tasks_with_the_right_answer(demo28_run):
    rows = load(demo28_run, "representative_tasks")["records"]
    assert {r["kind"] for r in rows} == {"missing_credit", "invoice"} and all(r["right_answer"] for r in rows)


def test_stage30_can_follow_the_money(demo28_run):
    last = load(demo28_run, "first_path_trace")["records"][-1]
    assert last["what"] == "final_balance"
    assert all(d["complete"] for d in load(demo28_run, "division_summaries")["records"])
