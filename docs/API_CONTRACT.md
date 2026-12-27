# API contract

Version 1. The server is [`meridian/web/server.py`](../meridian/web/server.py). It listens on `127.0.0.1` only, and all data is synthetic. Other projects
read the [export files](../exports/stage-28/), not this API. Money is in whole US cents, in fields that end in `_minor`. Rates are in basis points, in fields that end in `_bp`.

## Identity

Send `X-Meridian-User: <user id>`. Pages use a `persona` cookie instead. The IDs are in
[`config/identities.json`](../config/identities.json). They are simulated personas, **not authentication**.

## Stage 28, operations

Addresses begin with `/api/v1/stage28`. Another division gets 403. Records older than 48 hours give 409 until they are read again. [`test_s28_pipeline.py`](../tests/integration/test_s28_pipeline.py) checks this over HTTP.

| Route | Who | Body |
|---|---|---|
| `GET /cases/{id}`, `/comparisons`, `/surge` | staff; a customer only for the own case | none |
| `POST /cases/{id}/appeal` | the customer | `action_key`, `claim` (`bank_fee`), `claimed_minor` (at most $100.00), `reason` |
| `POST /cases/{id}/review` | a reviewer who took no part | `action_key`, `outcome` (`uphold`, `correct`), `reason`, and `corrected_minor` for `correct` |
| `POST /cases/{id}/approve-payment` | another reviewer or a risk officer | `action_key`, `payload_hash` |
| `POST /cases/{id}/pay` | operator, analyst | `action_key`, `amount_minor`. A repeat gives the first receipt |
| `POST /cases/{id}/refresh` | payments: analyst, reviewer, operator, risk officer. Loyalty and invoices: analyst, reviewer | none. If a loyalty or invoice record changed after the check, the case can no longer be decided here |
| `POST /cases/{id}/request-replay`, `/approve-replay` | loyalty analyst, then the manager | `action_key` |
| `POST /simulate` | operator. **Demo only** | `hours` (1 to 96): moves the clock |
| `POST /cases/{id}/decide` | the shared services lead | `action_key`, `outcome` (`accept`, `send_back`), `reason` |
| `POST /invoices/check` | shared services analyst, lead | `text` |

Export: `exports/stage-28/`. Its small stand-in readers are in [`test_stage_28_export.py`](../tests/contracts/test_stage_28_export.py).

## Answers and errors

Errors look like `{"error": {"code": "...", "message": "..."}}`.

| Status | Code | Meaning | What the caller should do |
|---|---|---|---|
| 200 | | read, or a repeat of a finished action | nothing |
| 201 | | a new action was recorded | keep the receipt |
| 400 | `invalid_request`, `invalid_scenario` | bad field, value or JSON | fix it, then send a new action key |
| 401 | `unknown_identity` | no known identity | send one |
| 403 | `not_allowed` | wrong role, tenant or customer, or not independent | another person must act |
| 403 | `not_local` | wrong host name or origin | use `localhost` |
| 404 | `not_found` | no such case, report or address | check the ID |
| 409 | `action_key_conflict` | the key was used for a different request | send a new key |
| 409 | `invalid_state` | the case is not in a state that allows this | read the case again |
| 500 | `server_error` | our fault. Nothing was saved | send the same key again |

`GET /api/v1/health` answers anyone on this computer with `status`, `version` and the number of cases. `POST /session` switches persona.
