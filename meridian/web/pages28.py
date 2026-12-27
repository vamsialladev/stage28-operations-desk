"""Pages for operations. Same rules as the other pages: `static=True` leaves out every form."""

from __future__ import annotations

from typing import Any

from meridian.core.approvals import Identity
from meridian.core.money import fmt
from meridian.stages.s23_config import identities
from meridian.stages.s28_config import COMO, ETEC, FINS, HOSP
from meridian.stages.s28_invoices import FLAGS
from meridian.stages.s28_loyalty import walk
from meridian.web.pages import Site, esc, table, when, words

LANGS = ("en", "es")
OWN = {"payments": FINS, "loyalty": HOSP, "stock": COMO, "invoices": ETEC}
KINDS = {"first_refund": "First refund", "reversal": "Reversal of it", "corrected": "Corrected refund"}
STATES = {"open": "No appeal yet", "appealed": "Appeal waiting for a reviewer", "upheld": "First result kept",
          "ruled": "Right amount set, payment not approved", "payment_approved": "Payment approved, not sent",
          "payment_started": "Sent, answer unknown", "corrected": "Corrected", "request_replay": "Credit can be asked for",
          "replay_requested": "Waiting for a manager", "credited": "Points posted", "correct_the_number": "Correct the number",
          "explain_no_credit": "Explain why there is no credit", "wait": "Wait, points are on the way",
          "ask_a_person": "A person must look", "matched": "Matched", "needs_a_person": "Needs a person",
          "accepted": "Accepted by a person", "sent_back": "Sent back to the supplier"}
EVENTS = {"appeal_opened": "Customer appealed", "appeal_upheld": "First result kept", "correction_ruled": "Right amount set",
          "payment_approved": "Payment approved", "payment_started": "Payment started", "correction_posted": "Correction booked",
          "data_refreshed": "Records read again", "credit_checked": "Posting steps checked", "replay_requested": "Credit asked for",
          "replay_approved": "Credit approved and posted", "invoice_checked": "Invoice checked", "exception_decided": "Decided by a person"}
TEXT = {
    "en": {"title": "Your refund", "paid": "Refunded so far", "form": "Something is still missing?",
           "why": "Tell us what happened", "amount": "Bank fee you paid, in dollars", "send": "Send appeal",
           "done": "We have your appeal. A person who has not worked on your case will look at it.",
           "open": "We are looking at your appeal.", "answer": "Our answer", "other": "Español", "entries": "What we booked", "head": ("Entry", "Amount"), "written": "",
           "error": "This could not be sent. Check the amount and the text, then try again.",
           "note": "Example with synthetic data. No real money.", "kinds": KINDS},
    "es": {"title": "Su reembolso", "paid": "Reembolsado hasta ahora", "form": "¿Todavía falta algo?",
           "why": "Cuéntenos qué pasó", "amount": "Comisión bancaria que pagó, en dólares", "send": "Enviar apelación",
           "done": "Recibimos su apelación. La revisará una persona que no ha trabajado en su caso.",
           "open": "Estamos revisando su apelación.", "answer": "Nuestra respuesta", "other": "English",
           "entries": "Lo que registramos", "head": ("Registro", "Importe"),
           "written": "Escrita por nuestro equipo en inglés:", "error": "No se pudo enviar. Revise el importe y el texto e inténtelo de nuevo.",
           "note": "Ejemplo con datos sintéticos. No es dinero real.",
           "kinds": {"first_refund": "Primer reembolso", "reversal": "Anulación", "corrected": "Reembolso corregido"}}}


def name(user_id: str) -> str:
    who = identities().get(user_id)
    return who.name if who else "The system"


def share(o: dict[str, Any], k: str) -> str:
    return f"{o[k]} of {o['cases']}"


class OperationsSite(Site):
    brand = "Operations"
    nav = (("home", "Four divisions"), ("payments", "Payments"), ("loyalty", "Loyalty"), ("stock", "Stock"),
           ("invoices", "Invoices"))
    home_path = "/operations"

    def url(self, page: str) -> str:
        if self.static:
            return "index.html" if page == "home" else f"{page.replace('/', '-')}.html"
        return "/operations" if page == "home" else f"/operations/{page}"

    def notice(self) -> str:
        return ("Fictional company, synthetic data. No AI model is called, the payment provider is simulated and no money "
                "moves. ") + ("This is a recorded example: it is read-only." if self.static
                              else "Runs on this computer only. People are simulated.")

    def form(self, case_id: str, action: str, title: str, text: str, button: str, inner: str = "", plain: bool = False,
             quiet: bool = False) -> str:
        if self.static:
            return ""
        return (f'<form class="panel" data-api="/api/v1/stage28/cases/{case_id}/{action}"'
                f'{" data-kind=plain" if plain else ""} data-done="Saved."><h2>{esc(title)}</h2><p>{text}</p>{inner}'
                f'<button type="submit"{" class=quiet" if quiet else ""}>{esc(button)}</button><p role="status" '
                f'aria-live="polite"></p><p><a data-reload hidden href="{self.url(f"case/{case_id}")}">Show the updated '
                'page</a></p></form>')

    def again(self, v: dict[str, Any]) -> str:
        return "" if v["data"]["fresh"] else self.form(
            v["case_id"], "refresh", "Read the records again", "The records behind this case are more than 48 hours old, "
            "so nothing can be decided on them.", "Read again", plain=True)

    @staticmethod
    def reason(ident: str) -> str:
        return (f'<label for="{ident}">Reason (kept on record)</label><textarea id="{ident}" name="reason" rows="2" '
                'minlength="5" maxlength="500" required></textarea>')

    @staticmethod
    def log(events: list[dict[str, Any]]) -> str:
        rows = "".join(f'<tr><th scope="row">{esc(EVENTS[e["type"]])}</th><td data-label="Who">{esc(name(e["actor"]))}</td>'
                       f'<td data-label="When">{when(e["ts"])}</td></tr>' for e in events)
        return "<h2>History</h2>" + table("History", [("Step", False), ("Who", False), ("When", False)], rows)

    @staticmethod
    def comparison(c: dict[str, Any], label: str) -> str:
        rows = "".join(f'<tr><th scope="row">{esc(o["name"])}</th><td class="num" data-label="Right">{share(o, "right")}</td>'
                       f'<td class="num" data-label="Wrong">{o["wrong"]}</td><td class="num" data-label="To a person">'
                       f'{o["to_a_person"]}</td></tr>' for o in c["options"])
        said = "The simplest option won." if c["simplest_wins"] else \
            "The simplest option lost." if c["winner"] else "No option was good enough."
        return (f"<h2>{esc(c['question'])}</h2><p><strong>{said}</strong> {esc(c['why'])}</p>"
                + table(c["question"], [("Option", False), ("Right", True), ("Wrong", True), ("To a person", True)], rows)
                + f'<p class="label">{label}</p>')

    def error(self, code: int, message: str, who: Identity | None = None, path: str = "") -> str:
        """With the menu to switch person, or a customer who opens a staff page could never get back."""
        if path.startswith("/operations/appeal/"):
            return super().error(code, message, who, path)
        title = {403: "You cannot open this", 404: "We could not find that"}.get(code, "That did not work")
        home = "" if who and who.role == "customer" else f'<a href="{self.url("home")}">Go to the four divisions</a>, or '
        return self.page(title, f"<h1>{title}</h1><p>{esc(message)}</p><p>{home}{'s' if home else 'S'}witch who you are "
                                "viewing as at the top.</p>", who=who)

    # Four divisions -----------------------------------------------------------------------------------------------

    def home(self, ds: list[dict[str, Any]], c: dict[str, Any], surge: dict[str, Any], first: dict[str, Any],
             who: Identity | None = None, stale: frozenset[str] = frozenset()) -> str:
        old = sorted(stale & {e for d in ds for e in d["evidence_ids"]})
        warn = (f'<p class="verdict"><strong>Some evidence is out of date.</strong> {esc(", ".join(old))} no longer counts.'
                "</p>" if old else "")
        if first["status"] != "complete":
            warn += (f'<p class="verdict"><strong>The payment path is incomplete.</strong> {esc("; ".join(first["problems"]))}. '
                     "No amounts are shown, because they are not known.</p>")
        memos = ""
        for d in ds:
            alts = "".join(f'<li><strong>{"Chosen" if a["chosen"] else "Not chosen"}: {esc(a["name"])}.</strong> '
                           f'{esc(a["reason"])}</li>' for a in d["alternatives"])
            memos += (f'<h2>{esc(d["question"])}</h2><p><strong>{esc(d["recommendation"])}</strong> {esc(d["rationale"])}</p>'
                      f'<ul>{alts}</ul><p class="muted">Disagreement: {esc(d["dissent"])}</p><p class="muted">'
                      f'{esc(d["decision_id"])}. Recommended by {esc(d["recommender"])}, to be decided by '
                      f'{esc(d["approver"])}. Evidence: {esc(", ".join(d["evidence_ids"]))}.</p>')
        rows = "".join(f'<tr><th scope="row">{esc(x["division"])}</th><td class="num" data-label="A normal day">{x["per_day"]}'
                       f'</td><td class="num" data-label="Capacity">{x["capacity"]}</td><td class="num" data-label="Waiting '
                       f'after five days">{x["peak_backlog"]:,}</td><td class="num" data-label="Urgent work waiting">'
                       f'{x["high_impact_waiting"]:.0f}</td><td class="num" data-label="Days to catch up">'
                       f'{x["days_to_clear"]}</td></tr>' for k, x in surge.items() if k != "label")
        body = f"""<h1>Four divisions, one way of handling exceptions</h1>
<p class="lead">{esc(c['summary']['text'])}</p>{warn}
{memos}
<h2>What if three times the work arrives for five days?</h2>
<p>Urgent work goes first and is done the same day. The rest waits, and 25% overtime clears it afterwards.</p>
{table("Surge", [("Division", False), ("A normal day", True), ("Capacity", True), ("Waiting after five days", True), ("Urgent work waiting", True), ("Days to catch up", True)], rows)}
<p class="label">{esc(surge['label'])}</p>"""
        return self.page("Four divisions", body, current="home", who=who)

    # Payments -----------------------------------------------------------------------------------------------------

    def payments(self, rows: list[dict[str, Any]], first: dict[str, Any], who: Identity | None = None) -> str:
        cells = "".join(f'<tr><th scope="row"><a href="{self.url("case/" + r["case_id"])}">{r["case_id"]}</a></th>'
                        f'<td data-label="State">{esc(STATES[r["state"]])}</td></tr>' for r in rows)
        note = "" if first["status"] == "complete" else (
            f'<p class="verdict"><strong>Incomplete.</strong> {esc("; ".join(first["problems"]))}</p>')
        body = (f'<h1>Refunds that were already paid</h1><p class="lead">The first entry is never changed. A correction '
                f'cancels it, books the right amount and pays only the difference.</p>{note}'
                + table("Corrections", [("Case", False), ("State", False)], cells))
        return self.page("Payments", body, current="payments", who=who)

    @staticmethod
    def ledger(entries: list[dict[str, Any]], total: int, kinds: dict[str, str], label: str,
               head: tuple[str, str] = ("Entry", "Amount")) -> str:
        rows = "".join(f'<tr><th scope="row">{esc(kinds[e["kind"]])}</th><td class="num">{fmt(e["amount_minor"])}</td></tr>'
                       for e in entries)
        return table(label, [(head[0], False), (head[1], True)],
                     rows + f'<tr><th scope="row"><strong>Total</strong></th><td class="num"><strong>{fmt(total)}</strong>'
                            "</td></tr>", stack=False)

    def payment(self, v: dict[str, Any], who: Identity | None = None) -> str:
        i, b, p, forms = v["case_id"], v["balance"], v["payment"], self.again(v)
        role, me = (who.role, who.user_id) if who else ("", "")
        if v["state"] == "appealed" and role == "reviewer":
            forms += '<p class="verdict">You took part in this case, so another reviewer must look at it.</p>' \
                if me in v["involved"] else self.form(
                    i, "review", "Set the right amount", "This does not pay anything.", "Save",
                    '<input type="hidden" name="outcome" value="correct"><label for="right">Right refund in total, $</label>'
                    f'<input id="right" name="corrected_minor" type="number" step="0.01" min="0" data-scale="100" required>'
                    f'{self.reason("why-right")}')
            if me not in v["involved"]:
                forms += self.form(i, "review", "Keep the first result", "The customer gets your reason.", "Keep it",
                                   f'<input type="hidden" name="outcome" value="uphold">{self.reason("why-keep")}', quiet=True)
        if v["state"] in ("ruled", "payment_approved") and role in ("reviewer", "risk_officer") and me not in v["involved"]:
            forms += self.form(i, "approve-payment", f"Approve paying {fmt(p['amount_minor'])}",
                               f"To account {esc(p['account_ref'])}. Your approval covers this amount only and ends after 36 "
                               "hours.", "Approve", f'<input type="hidden" name="payload_hash" value="{p["payload_hash"]}">')
        if v["state"] in ("payment_approved", "payment_started") and role in ("operator", "analyst"):
            forms += self.form(i, "pay", f"Send {fmt(p['amount_minor'])}", "If it was already paid, the first receipt is used.",
                               "Send", f'<input type="hidden" name="action_key" value="{p["action_key"]}"><input type="hidden" '
                               f'name="amount_minor" value="{p["amount_minor"]}" data-scale="1">', plain=True)
        first = v["path"]
        steps = "".join(f'<li>{esc(x)}</li>' for x in (
            f"Stage 23 matched the payment, the customer disputed it: “{first['challenge']['reason'].replace('_', ' ')}”",
            f"The agent asked for a refund of {fmt(first['receipt']['amount_minor'])}",
            f"{len(first['request']['approvals'])} approval on record before it was paid",
            f"Receipt {first['receipt']['receipt_id']}, booked as {first['receipt']['ledger_entry_id']}"))
        said = next((e["payload"]["reason"] for e in reversed(v["events"]) if e["type"] in ("correction_ruled",
                                                                                            "appeal_upheld")), None)
        body = f"""<p><a href="{self.url('payments')}">All corrections</a></p><h1>Refund correction {i}</h1>
<p class="lead">{esc(STATES[v['state']])}</p>{f'<p><strong>Reason:</strong> {esc(said)}</p>' if said else ''}
{self.ledger(v['entries'], b['booked_minor'], KINDS, 'Entries')}
<p>Paid by the simulated provider: {fmt(b['paid_minor'])}. {'The books and the receipts agree.' if not b['difference_minor'] else 'The books and the receipts do NOT agree.'}</p>
{forms}<h2>Before the appeal</h2><ol>{steps}</ol>
{self.log(v['events'])}<p class="muted">Records read {when(v['data']['as_of'])}, usable until {when(v['data']['expires_at'])}. Kept readings: {v['data']['readings']}.</p>"""
        return self.page(f"Correction {i}", body, current="payments", who=who)

    def appeal(self, v: dict[str, Any], lang: str = "en") -> str:
        x, i = TEXT[lang], v["case_id"]
        other = "es" if lang == "en" else "en"
        link = f"customer-{other}.html" if self.static else f"/operations/appeal/{other}/{i}"
        form = "" if self.static or v["state"] != "open" else f"""<form class="panel" data-api="/api/v1/stage28/cases/{i}/appeal" data-done="{esc(x['done'])}" data-error="{esc(x['error'])}"><h2>{esc(x['form'])}</h2>
<input type="hidden" name="claim" value="bank_fee"><label for="fee">{esc(x['amount'])}</label><input id="fee" name="claimed_minor" type="number" step="0.01" min="0.01" max="100" data-scale="100" required>
<label for="why">{esc(x['why'])}</label><textarea id="why" name="reason" rows="3" minlength="5" maxlength="500" required></textarea>
<button type="submit">{esc(x['send'])}</button><p role="status" aria-live="polite"></p></form>"""
        said = f'<h2>{esc(x["answer"])}</h2><p>{esc(x["written"])} <span lang="en">{esc(v["answer"])}</span></p>' if v.get("answer") else \
            f"<p>{esc(x['open'])}</p>" if v["state"] == "appealed" else ""
        body = f"""<p><a href="{link}" lang="{other}">{x['other']}</a></p><h1>{esc(x['title'])}</h1>
<p class="lead">{esc(x['paid'])}: {fmt(v['balance']['paid_minor'])}</p>{said}{form}
<h2>{esc(x['entries'])}</h2>{self.ledger(v['entries'], v['balance']['booked_minor'], x['kinds'], x['entries'], x['head'])}
<p class="muted">{esc(x['note'])}</p>"""
        return self.page(x["title"], body, lang=lang, customer=True)

    # Loyalty ------------------------------------------------------------------------------------------------------

    def loyalty(self, rows: list[dict[str, Any]], c: dict[str, Any], who: Identity | None = None) -> str:
        rank = {"replay_requested": 0, "request_replay": 1, "ask_a_person": 2}
        cells = "".join(f'<tr><th scope="row"><a href="{self.url("case/" + r["case_id"])}">{r["case_id"]}</a></th>'
                        f'<td data-label="Property">{esc(r["body"]["property"])}</td><td class="num" data-label="Points">'
                        f'{r["body"]["points"]:,}</td><td data-label="Next step">{esc(STATES[r["state"]])}</td></tr>'
                        for r in sorted(rows, key=lambda r: (rank.get(r["state"], 9), r["case_id"])))
        body = (f'<h1>Missing loyalty points</h1><p class="lead">The posting steps are walked in order, up to the first '
                f'broken one. A manager approves every credit.</p>{self.comparison(c, "synthetic · measured on held-out cases")}'
                "<h2>Cases</h2>" + table("Cases", [("Case", False), ("Property", False), ("Points", True),
                                                   ("Next step", False)], cells))
        return self.page("Loyalty", body, current="loyalty", who=who)

    def credit(self, v: dict[str, Any], who: Identity | None = None) -> str:
        i, r, forms = v["case_id"], v["record"], ""
        if v["state"] in ("request_replay", "replay_requested") and who and who.role in ("analyst", "reviewer"):
            forms = self.again(v)
        if v["state"] == "request_replay" and who and who.role == "analyst":
            forms += self.form(i, "request-replay", f"Ask to post {r['points']:,} points", "A manager decides.", "Ask")
        if v["state"] == "replay_requested" and who and who.role == "reviewer":
            forms += self.form(i, "approve-replay", f"Post {r['points']:,} points", "This changes the member's balance, once.",
                              "Approve and post")
        says = {True: "In order", False: "Broken here", None: "Not known"}
        steps = "".join(f'<li>{esc(s["step"].capitalize())}: <strong>{says[s["ok"]]}</strong></li>'
                        for s in walk(r)["steps"])
        body = f"""<p><a href="{self.url('loyalty')}">All cases</a></p><h1>Missing points {i}</h1>
<p class="lead">{esc(STATES[v['state']])}</p><p>{esc(r['property'])}, {v['days_since_stay']} days after the stay, {r['points']:,} points.</p>
<h2>Steps</h2><ol>{steps}</ol><p class="muted">The desk wrote: “{esc(r['note'])}”. The steps do not read this note.</p>
{forms}{self.log(v['events'])}"""
        return self.page(f"Missing points {i}", body, current="loyalty", who=who)

    # Stock --------------------------------------------------------------------------------------------------------

    def stock(self, d: dict[str, Any], s: dict[str, Any], cfg: dict[str, Any], who: Identity | None = None) -> str:
        frows = "".join(f'<tr><th scope="row">{esc(o["name"])}</th><td class="num" data-label="To choose">'
                        f'{o["selection_error"]:,}</td><td class="num" data-label="Final 26 weeks">{o["final_error"]:,}</td>'
                        "</tr>" for o in d["options"])
        srows = "".join(f'<tr><th scope="row">{esc(o["name"])}</th><td class="num" data-label="Short">{o["short_units"]:,}'
                        f'</td><td class="num" data-label="Left over">{o["left_units"]:,}</td><td class="num" '
                        f'data-label="Cost">{fmt(o["cost_minor"], 0)}</td></tr>' for o in s["options"])
        stores = "".join(f'<tr><th scope="row">{esc(k)}</th>' + "".join(
            f'<td class="num" data-label="{esc(o["name"])}">{o["short_bp_by_store"][k] / 100:.1f}%</td>'
            for o in s["options"]) + "</tr>" for k in cfg["stores"])
        body = f"""<h1>Scarce stock in three stores</h1>
<p class="lead">Supply covers {cfg['supply_bp_of_forecast'] / 100:.0f}% of the forecast. One store can be short while another has some left.</p>
<h2>{esc(d['question'])}</h2><p><strong>{esc(d['winner'].capitalize())}</strong> {'also did best' if d['held_up'] else 'did NOT do best'} in the final weeks, which had no part in the choice.</p>
{table("Forecasts, units wrong", [("Method", False), ("Weeks used to choose", True), ("Final 26 weeks", True)], frows)}
<p class="label">synthetic · measured</p>
<h2>{esc(s['question'])}</h2><p>On cost, <strong>{esc(s['winner'])}</strong> wins. The second table shows who pays for it.</p>
{table("Stock rules", [("Rule", False), ("Units short", True), ("Units left over", True), ("Cost", True)], srows)}
{table("Demand not met per store", [("Store", False), *((o["name"], True) for o in s["options"])], stores, caption="Share of demand not met")}
<p class="label">synthetic · projected</p>"""
        return self.page("Stock", body, current="stock", who=who)

    # Invoices -----------------------------------------------------------------------------------------------------

    def invoices(self, rows: list[dict[str, Any]], c: dict[str, Any], who: Identity | None = None) -> str:
        cells = "".join(f'<tr><th scope="row"><a href="{self.url("case/" + r["case_id"])}">{r["case_id"]}</a></th>'
                        f'<td data-label="Problem">{esc("; ".join(FLAGS[f] for f in r["flags"])) or "None"}</td>'
                        f'<td data-label="State">{esc(STATES[r["state"]])}</td></tr>'
                        for r in sorted(rows, key=lambda r: (r["state"] != "needs_a_person", r["case_id"])))
        body = (f'<h1>Invoices against orders</h1><p class="lead">Each invoice is compared with its order and the goods '
                f'receipt. Nothing here pays an invoice.</p>{self.comparison(c, "synthetic · measured")}'
                "<h2>Invoices</h2>" + table("Invoices", [("Invoice", False), ("Problem", False), ("State", False)], cells))
        return self.page("Invoices", body, current="invoices", who=who)

    def invoice(self, v: dict[str, Any], who: Identity | None = None) -> str:
        i, f, o, forms = v["case_id"], v["fields"], v["order"], ""
        if v["state"] == "needs_a_person" and who and who.role in ("analyst", "reviewer"):
            forms = self.again(v)
        if v["state"] == "needs_a_person" and who and who.role == "reviewer":
            forms += self.form(i, "decide", "Send it back", "The supplier gets your reason.", "Send back",
                              f'<input type="hidden" name="outcome" value="send_back">{self.reason("why-back")}') + self.form(
                i, "decide", "Accept it", "A person still has to release the payment.", "Accept",
                f'<input type="hidden" name="outcome" value="accept">{self.reason("why-accept")}', quiet=True)
        flags = "".join(f"<li>{esc(FLAGS[x])}</li>" for x in v["flags"]) or "<li>No problem found</li>"
        got = (f'<dl class="pairs"><dt>Supplier</dt><dd>{esc(f["vendor"])}</dd><dt>Order</dt><dd>{esc(f["po"])}</dd>'
               f'<dt>Billed</dt><dd>{fmt(f["amount_minor"])}</dd><dt>Ordered</dt>'
               f'<dd>{fmt(o["amount_minor"]) if o else "No such order"}</dd></dl>' if f else "")
        body = f"""<p><a href="{self.url('invoices')}">All invoices</a></p><h1>Invoice {i}</h1>
<p class="lead">{esc(STATES[v['state']])}</p><ul>{flags}</ul>{got}
<h2>As it arrived</h2><pre tabindex="0" aria-label="Invoice text">{esc(v['text'])}</pre><p class="muted">Only the four fields are read. Instructions in the text do nothing.</p>
{forms}{self.log(v['events'])}"""
        return self.page(f"Invoice {i}", body, current="invoices", who=who)


__all__ = ["LANGS", "OperationsSite", "words"]
