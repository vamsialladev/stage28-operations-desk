"""The tab about the real model run. It reads the saved run in `reports/real-runs/`, and calls no model."""

from __future__ import annotations

import re
from math import sqrt

import streamlit as st

from explorer import figures as fx
from explorer.parts import REPO, md, rows

SUMMARY = fx.data("reports/real-runs/summary.json")
STAGE = SUMMARY["stages"]["28"]
RUN = SUMMARY["runs"]["2"]
NAMES = SUMMARY["models"]
SINCE = f"{SUMMARY['label']}, {SUMMARY['days'][0]}"


def pointer() -> None:
    """On the first tab: what came later, in two sentences."""
    st.info(
        md(
            f"**Later, with real models:** {STAGE['short']} This changed or added to the advice. See the tab "
            f"**{fx.GROUPS['real']}**. The other tabs show the simulated results from before that run."
        )
    )


def interval(share: str) -> str:
    """The 95% Wilson interval of "94 of 120", worked out as in the report. A test compares the two."""
    k, n = map(int, share.split(" of "))
    z2 = 1.959963984540054**2
    middle = (k / n + z2 / (2 * n)) / (1 + z2 / n)
    half = sqrt(z2 * (k / n * (1 - k / n) / n + z2 / (4 * n * n))) / (1 + z2 / n)
    return f"{100 * max(0, middle - half):.1f}% to {100 * min(1, middle + half):.1f}%"


def speed(model: str) -> dict[str, str]:
    use, paid = fx.data(RUN["report"])["models"][model]["usage"], RUN["usage"][model]
    return {
        "Model": NAMES[model],
        "Calls that came back": f"{paid['calls_answered']:,}",
        "Lost calls": str(paid["calls_lost"]),
        "Cost for 1,000 tasks": md(f"${paid['microusd_per_1000_tasks'] / 1e6:.2f}"),
        "Cost of those calls": md(f"${paid['cost_microusd'] / 1e6:.2f}"),
        "p50": f"{use['p50_ms'] / 1000:.2f} s",
        "p95": f"{use['p95_ms'] / 1000:.2f} s",
    }


def real_tab(figures: list[fx.Figure]) -> None:
    st.warning(md(f"**{STAGE['short']}**"))
    st.markdown(
        f"The same question went to two real models, with {RUN['cases']} sealed cases. The figures on this tab are "
        f"**{SINCE}**. The figures on the other tabs are from before that run."
    )
    rows(figures, "real")
    st.table([dict(zip(("Result", *NAMES.values()), map(md, r), strict=True)) for r in STAGE["table"]])
    st.markdown(md(STAGE["finding"]))
    st.subheader("How sure the counts are")
    shares = [r for r in STAGE["table"] if all(re.fullmatch(r"\d+ of \d+", x) for x in r[1:])]
    names = ("95% interval", *NAMES.values())
    st.table([dict(zip(names, (r[0], *map(interval, r[1:])), strict=True)) for r in shares])
    st.caption("With new cases of the same kind, the true share probably lies in this range. Few cases make it wide.")
    st.subheader("What it cost, and how long it took")
    st.table([speed(m) for m in NAMES])
    st.caption(
        "Half of the calls came back within p50, and 95% within p95. Measured from one home connection, with up to "
        "four calls at once."
    )
    st.subheader("What changes")
    left, right = st.columns(2)
    left.markdown(md(f"**Before**  \n{STAGE['before']}"))
    right.markdown(md(f"**Now**  \n{STAGE['after']}"))
    st.markdown(md(f"**Where it stands**  \n{SUMMARY['status']} It concerns {' and '.join(STAGE['decisions'])}."))
    st.subheader("Limits")
    st.markdown(md(f"- {STAGE['limits']}\n- {SUMMARY['limits']}"))
    st.markdown(
        f"[The run]({REPO}/blob/main/{RUN['report']}) · [Cases, prompt and every answer]({REPO}/tree/main/realruns) · "
        f"[The note]({REPO}/blob/main/docs/stages/28/REAL_MODEL_RUN.md)"
    )
