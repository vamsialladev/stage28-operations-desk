"""The 95% intervals on the tab about the real model run are the ones of the report."""

from __future__ import annotations

import re

from explorer import figures as fx
from explorer import real


def shares(x):
    if isinstance(x, dict):
        if x.get("interval_bp") and "passed" in x:
            yield x
        for v in x.values():
            yield from shares(v)


def test_the_explorer_shows_the_intervals_of_the_report():
    saved = list(shares(fx.data(real.RUN["report"])["models"]))
    assert saved
    for x in saved:
        shown = [float(v) for v in re.findall(r"[\d.]+(?=%)", real.interval(f"{x['passed']} of {x['cases']}"))]
        assert [abs(a - b / 100) < 0.06 for a, b in zip(shown, x["interval_bp"], strict=True)] == [True, True]
