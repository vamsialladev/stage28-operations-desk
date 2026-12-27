from __future__ import annotations

import os
from pathlib import Path

import pytest
from playwright.sync_api import expect

pytestmark = pytest.mark.browser
AXE = Path(os.environ.get("AXE_PATH", Path(__file__).parents[2] / "node_modules/axe-core/axe.min.js"))
CASE = "/operations/case/CASE-000002"
CUST, REVIEWER, INVOLVED, RISK, OP = "u-cust-7", "u-reviewer-1", "u-reviewer-2", "u-risk-1", "u-operator-1"


def first(site, tenant, state):
    st = site[1].office.store
    return next(c["case_id"] for c in st.cases(tenant) if st.state(c) == state)


def every_page(site):
    return [("/operations", "u-product-1"), ("/operations/payments", RISK), ("/operations/loyalty", "u-hosp-1"),
            ("/operations/stock", "u-como-1"), ("/operations/invoices", "u-etec-1"), (CASE, REVIEWER),
            (f"/operations/case/{first(site, 't-hosp', 'replay_requested')}", "u-hosp-2"),
            (f"/operations/case/{first(site, 't-etec', 'needs_a_person')}", "u-etec-2"),
            ("/operations/appeal/en/CASE-000002", CUST), ("/operations/appeal/es/CASE-000002", CUST)]


def press(page, form):
    said = page.locator(f"form[data-api$='{form}'] [role=status]").first
    said.evaluate("e => { e.textContent = '' }")  # or a second press reads the first answer
    page.locator(f"form[data-api$='{form}'] button[type=submit]").first.click()
    expect(said).not_to_be_empty()
    return said.inner_text()


def test_the_whole_correction_in_the_browser(office_day, open_page):
    """The path the demo video follows: customer in Spanish, then two different people, then the payment."""
    page = open_page("/operations/appeal/es/CASE-000002", CUST)
    assert page.get_attribute("html", "lang") == "es" and "Su reembolso" in page.inner_text("h1")
    assert page.locator("thead").first.inner_text().split() == ["Registro", "Importe"]
    page.fill("#fee", "15.00")
    page.fill("#why", "Mi banco me cobró una comisión")
    assert "Recibimos su apelación" in press(page, "appeal")
    page = open_page(CASE, INVOLVED)
    assert "another reviewer must look" in page.inner_text("main")
    assert page.locator("form[data-api$=review]").count() == 0
    page = open_page(CASE, REVIEWER)
    page.fill("#right", "1505.00")
    page.fill("#why-right", "The fee followed from our mistake")
    assert press(page, "review") == "Saved."
    page = open_page(CASE, REVIEWER)
    assert page.locator("form[data-api$=approve-payment]").count() == 0
    page = open_page(CASE, RISK)
    assert "Approve paying $15.00" in page.inner_text("main")
    assert press(page, "approve-payment") == "Saved."
    page = open_page(CASE, OP)
    assert press(page, "/pay") == "Saved."
    page = open_page(CASE, REVIEWER)
    text = page.inner_text("main")
    assert "Corrected" in text and "The books and the receipts agree" in text
    cells = page.locator("table").first.locator("tbody td").all_inner_texts()
    assert [c.replace("\u2212", "-") for c in cells] == ["-$1,490.00", "$1,490.00", "-$1,505.00", "-$1,505.00"]
    app = office_day[1]
    assert sum(r["case_id"] == "CASE-000002" for r in app.desk.provider.receipts("t-fins")) == 2


def test_a_manager_posts_points_with_the_keyboard_only(office_site, open_page):
    case = first(office_site, "t-hosp", "replay_requested")
    page = open_page("/operations/loyalty", "u-hosp-2")

    def tab_to(selector):
        for _ in range(60):
            page.keyboard.press("Tab")
            if page.evaluate("s => document.activeElement.matches(s)", selector):
                assert page.evaluate("getComputedStyle(document.activeElement).outlineStyle") != "none"
                return
        raise AssertionError(f"Tab never reached {selector}")
    tab_to(f"a[href$='{case}']")
    page.keyboard.press("Enter")
    page.wait_for_url(f"**/operations/case/{case}")
    tab_to("form[data-api$=approve-replay] button")
    page.keyboard.press("Enter")
    expect(page.locator("form[data-api$=approve-replay] [role=status]")).to_have_text("Saved.")
    page.keyboard.press("Enter")
    expect(page.locator(".lead")).to_have_text("Points posted")


def test_a_customer_can_switch_back_to_staff(office_site, open_page):
    """The customer's own page has no menu. The staff page they may not open does."""
    page = open_page("/operations", CUST, expect_errors=True)
    assert page.inner_text("h1") == "You cannot open this"
    page.locator("#persona").select_option("u-reviewer-1")
    page.get_by_role("button", name="Switch").click()
    page.wait_for_url("**/operations")
    assert page.inner_text("h1").startswith("Four divisions")


def test_old_records_block_the_page_until_they_are_read_again(office_day, open_page):
    office_day[1].office.store.clock.tick(48 * 60)
    page = open_page(CASE, REVIEWER)
    assert "nothing can be decided" in page.inner_text("main")
    assert press(page, "refresh") == "Saved."
    assert page.locator("form[data-api$=refresh]").count() == 1
    page = open_page(CASE, REVIEWER)
    assert page.locator("form[data-api$=refresh]").count() == 0 and "Kept readings: 2" in page.inner_text("main")


@pytest.mark.parametrize("width", [375, 1280])
def test_operations_pages_at_two_widths_without_errors(office_site, open_page, width):
    for path, user in every_page(office_site):
        page = open_page(path, user, width)
        assert page.evaluate("document.documentElement.scrollWidth") <= width, f"{path} scrolls sideways at {width}"
        assert page.locator("h1").count() == 1, path


@pytest.mark.parametrize("dark", [False, True])
def test_operations_pages_pass_axe(office_site, open_page, dark):
    if not AXE.exists():
        pytest.skip("axe-core is not installed; set AXE_PATH")
    for path, user in every_page(office_site):
        page = open_page(path, user, dark=dark)
        page.evaluate(AXE.read_text(encoding="utf-8"))
        found = page.evaluate("axe.run().then(r => r.violations.map(v => v.id + ': ' + v.nodes[0].html))")
        assert found == [], f"{path}: {found}"
