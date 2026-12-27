"""Operations Desk Results Explorer: the saved results of Stage 28, read-only.

It reads committed files in `reports/stage-28/` and `exports/stage-28/`, the same ones the read-only snapshot is built
from. It calls no AI model, needs no key, runs no test and saves nothing. Run it:

    python -m pip install -r explorer/requirements.txt
    python -m streamlit run explorer/streamlit_app.py

Fictional company, synthetic data.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import streamlit as st  # noqa: E402

from explorer import figures as fx  # noqa: E402
from explorer.parts import decision, evidence_tab, footer, headline, md, rows, table, when, words  # noqa: E402
from explorer.real import pointer, real_tab  # noqa: E402

STEPS = {
    "match_decided": "The payment found no settlement",
    "challenged": "The customer objected",
    "escalated": "The customer asked for a person",
    "refund_requested": "The agent proposed a refund",
    "refund_approved": "A reviewer approved it",
    "refund_paid": "The first refund was paid",
    "refund_booked": "It was booked",
    "appeal_opened": "The customer appealed: a bank fee is missing",
    "correction_ruled": "Another reviewer set the right amount",
    "payment_approved": "A risk officer approved the difference",
    "payment_started": "The operator pressed Send",
    "difference_paid": "The difference was paid",
    "reversal_booked": "The first entry was reversed",
    "corrected_booked": "The corrected refund was booked",
    "final_balance": "Books and receipts agree",
}


def pick(key: str) -> dict:
    return next(d for d in fx.records("decisions") if d["decision_id"] == key)


def answer_tab(figures: list[fx.Figure]) -> None:
    summary = fx.report("comparisons")["summary"]["text"]
    st.warning(md(f"**{summary}** One office can serve four divisions, but each needs its own rule."))
    headline(figures, "answer")
    pointer()
    st.subheader("The four recommendations")
    st.table(
        [
            {
                "Division": s["division"],
                "Problem": s["problem"],
                "Recommendation": md(pick(s["decision_id"])["recommendation"]),
            }
            for s in fx.records("division_summaries")
        ]
    )
    st.markdown(md(f"**Where they stand**  \n{pick('DEC-280001')['approval_status']}"))
    st.caption(
        "The people who disagree and decide here are simulated. Dates in the data follow the project's simulated "
        "calendar, in 2027."
    )


def refund_tab(figures: list[fx.Figure]) -> None:
    st.markdown(
        "A refund had been paid, and it was short. The first entry is never edited. A reversal and a corrected entry "
        "follow it, and only the difference leaves the bank."
    )
    rows(figures, "refund")
    st.subheader("One case, from the complaint to the balance")
    table(
        [
            {
                "When (simulated)": when(r["ts"]),
                "Stage": r["stage"],
                "What happened": STEPS.get(r["what"], words(r["what"])),
                "Amount": "" if r["amount_minor"] is None else fx.money(r["amount_minor"], cents=True),
            }
            for r in fx.records("first_path_trace")
        ]
    )
    st.caption("Stages 23 and 24 are earlier projects in this portfolio. The provider is simulated and no money moves.")
    with st.expander("The decision in full"):
        decision(pick("DEC-280001"))


def options(key: str) -> list[dict]:
    return [
        {
            "Option": o["name"],
            "Right": str(o["right"]),
            "Wrong": str(o["wrong"]),
            "To a person": str(o["to_a_person"]),
            "Cases": str(o["cases"]),
        }
        for o in fx.report("comparisons")[key]["options"]
    ]


def loyalty_tab(figures: list[fx.Figure]) -> None:
    st.markdown(
        "A member says that points are missing. Walking the posting steps finds the first one that broke. Two "
        "classifiers were tested against that on the same 60 cases, and lost."
    )
    rows(figures, "loyalty")
    st.table(options("loyalty"))
    st.subheader("The 120 cases")
    cases = fx.records("loyalty_cases")
    known = sorted({c["action"] for c in cases})
    left, right = st.columns(2)
    actions = left.multiselect("Action", known, format_func=words, key="actions")
    places = right.multiselect("Property", sorted({c["property"] for c in cases}), key="places")
    shown = [c for c in cases if (not actions or c["action"] in actions) and (not places or c["property"] in places)]
    st.caption(f"Showing {len(shown)} of {len(cases)} cases. Member numbers and notes are not in the export.")
    table(
        [
            {
                "Case": c["case_id"],
                "Property": c["property"],
                "Days since the stay": c["days_since_stay"],
                "Points": c["points"],
                "First broken step": words(c["cause"]),
                "Action": words(c["action"]),
                "Now": words(c["state"]),
            }
            for c in shown
        ]
    )
    with st.expander("The decision in full"):
        decision(pick("DEC-280002"))


def stock_tab(figures: list[fx.Figure]) -> None:
    st.markdown(
        "There is less stock than demand. Sending it where the margin is highest costs less on paper. It also leaves "
        "one store without almost half of what its shoppers want, so it is not recommended."
    )
    rows(figures, "stock")
    stock = fx.report("comparisons")["stock"]
    st.subheader("Demand that each store misses")
    st.table(
        [
            {"Rule": o["name"], **{store: f"{bp / 100:.1f}%" for store, bp in o["short_bp_by_store"].items()}}
            for o in stock["options"]
        ]
    )
    st.subheader("The last week, product by product")
    product = st.selectbox("Product", sorted({x["product"] for x in stock["last_week"]}), key="product")
    table(
        [
            {
                "Rule": x["method"],
                "Store": store,
                "Forecast": x["forecast"][store],
                "Sent": x["allocated"][store],
                "Short": x["short"][store],
                "Left over": x["left_over"][store],
            }
            for x in stock["last_week"]
            if x["product"] == product
            for store in x["allocated"]
        ]
    )
    st.caption("The forecast error is measured on synthetic sales. The stock cost is projected.")
    with st.expander("The decision in full"):
        decision(pick("DEC-280003"))


def invoices_tab(figures: list[fx.Figure]) -> None:
    rows(figures, "invoices")
    st.table(options("invoices"))
    st.caption("The app never pays an invoice. A person releases every payment run. Synthetic · measured.")
    with st.expander("The decision in full"):
        decision(pick("DEC-280004"))


def surge_tab(figures: list[fx.Figure]) -> None:
    surge = fx.report("surge")
    divisions = {k: v for k, v in surge.items() if isinstance(v, dict)}
    st.markdown(
        "Three times the normal work arrives for five days. Urgent work goes first and fits in every division. "
        "The rest waits, and overtime works it off afterwards."
    )
    rows(figures, "surge")
    chosen = st.selectbox("Division", list(divisions), format_func=lambda k: divisions[k]["division"], key="division")
    d = divisions[chosen]
    st.line_chart(
        [
            {"Day": x["day"], "Waiting": x["waiting"], "Urgent work waiting": x["high_impact_waiting"]}
            for x in d["table"]
        ],
        x="Day",
        y=["Waiting", "Urgent work waiting"],
    )
    st.caption(
        f"{d['division']}: {d['per_day']} {d['unit']} on a normal day, room for {d['capacity']}, and at most "
        f"{d['peak_backlog']:,} waiting. A calculation from planning inputs, not an observation. Synthetic · projected."
    )


def main() -> None:
    st.set_page_config(page_title="Operations Desk Results Explorer", page_icon="🧭", layout="wide")
    st.title("Operations Desk Results Explorer")
    st.markdown(
        "Can four divisions share one way of handling exceptions, and where is a simple rule enough? These are the "
        "**saved results**. Nothing runs here, and every headline figure has a **Source** button."
    )
    st.info(
        "**Fictional company, synthetic data. This page calls no AI model.** The payment provider is simulated and no "
        "money moves. The operations app itself runs on one computer and is not hosted."
    )
    figures = fx.load()
    tabs = st.tabs([*fx.GROUPS.values(), "Evidence"])
    shows = (answer_tab, real_tab, refund_tab, loyalty_tab, stock_tab, invoices_tab, surge_tab, evidence_tab)
    for tab, show in zip(tabs, shows, strict=True):
        with tab:
            show(figures)
    footer()


main()
