"""What is particular to this explorer: the filters and the pickers."""

from __future__ import annotations

from test_app import page, text  # noqa: F401


def test_loyalty_cases_can_be_filtered(page):  # noqa: F811
    page.multiselect(key="actions").set_value(["wait"]).run()
    assert not page.exception and "Showing 22 of 120 cases." in text(page)
    page.multiselect(key="places").set_value(["Beach Resort"]).run()
    assert not page.exception and "of 120 cases." in text(page)


def test_every_product_and_division_can_be_opened(page):  # noqa: F811
    for key, said in (("product", ""), ("division", "waiting. A calculation from planning inputs")):
        box = page.selectbox(key=key)
        assert len(box.options) >= 4
        for n in range(len(box.options)):
            page.selectbox(key=key).select_index(n).run()
            assert not page.exception and said in text(page), (key, n)


def test_the_story_of_the_refund_ends_with_agreement(page):  # noqa: F811
    steps = [f for f in page.dataframe if "What happened" in f.value.columns][0].value
    assert steps["What happened"].iloc[-1] == "Books and receipts agree" and steps["Amount"].iloc[-1] == "-$1,505.00"
    assert not [x for x in steps["What happened"] if x[0].islower()]  # every step has words of its own
