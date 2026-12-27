# Security

This is a local demonstration with a fictional company and synthetic data. The app is not hosted, and it is not ready to be.
The Results Explorer in `explorer/` is a separate read-only page, made to be hosted. It reads saved files, and has no form that
stores anything, no key, no database and no sign-in.

## What is protected, and how

| Risk | Control | Test |
|---|---|---|
| Someone unknown calls the API | 401 | `test_unknown_identity_is_401` |
| History is rewritten | database triggers refuse edits and deletions | `test_append_only_tables_refuse_update_and_delete` |
| Another website drives the app | host and origin allow-list, JSON-only writes, `SameSite=Strict` cookie | `test_other_sites_cannot_reach_the_app` |
| An error page leaks internals | a plain message, no stack trace | `test_pages_have_security_headers_and_hide_errors` |
| `reset` deletes a real file | refuses any database without the synthetic marker | `test_reset_refuses_anything_not_synthetic` |
| Private text reaches the public snapshot | scan first, and write nothing if it finds a problem | `test_hygiene_scan_blocks_and_writes_nothing` |
| A correction is paid twice | one key per correction, unique receipt, and a look for the receipt before every payment | `test_duplicate_correction_pays_once`, `test_crash_after_the_provider_paid_is_booked_from_the_receipt` |
| One person sets the amount and releases the money | refused by the server | `test_the_person_who_set_the_amount_cannot_release_the_money` |
| Somebody judges an appeal against their own decision | everybody named in the earlier records is refused | `test_reviewer_took_no_part` |
| A decision rests on old or changed records | records count for 48 hours, and an approval covers one state of them | `test_stale_data_blocks_action_then_recovers`, `test_old_or_changed_records_block_loyalty_and_invoices`, `test_appeal_after_records_change_between_check_and_write` |
| Another division opens a case | refused, and the attempt is kept | `test_tenant_isolation` |
| The shared list of approved payments hides a real double payment from Stage 24 | only an exact match of key, content, case and amount is accepted | `test_stage24_accepts_an_approved_correction_and_still_stops_for_a_strange_receipt` |
| Text in an invoice or a note gives orders | only four fields are read, and the steps do not read the note | `test_an_invoice_cannot_give_orders`, `test_a_note_cannot_give_orders` |
| Personal details in a written reason | removed before storage, by pattern | `test_personal_details_are_removed_from_reasons` |
| Member numbers reach the export | left out | `test_exports_never_hold_a_member_number` |

This stage uses code of earlier stages. Their own risks and tests belong to those projects and are not repeated here.

## What is not protected

- **There is no sign-in.** Anyone at this computer can pick any persona. That is why the server listens on `127.0.0.1` only.
- An approval proves that a person clicked, not that the person looked.
- The database file is not encrypted.
- There is no rate limit and no session expiry.
- Redaction and the snapshot scan look for patterns. Both can miss unusual formats.
- The database refuses edits made through the app. Someone with the file could still remove that protection.
- The server does not read a body sent with a `GET`, and it answers an unknown method such as `PUT` with a plain page. On this computer only, that is
  untidy and not a leak. Behind a proxy it would need fixing first.
- The simulated provider has no sign-in of its own. A real one needs its own credentials.
- The demo control (`POST /simulate`) moves the clock. A real service must not have it.
- The check just before paying holds a database lock while the simulated provider answers. A real, slow provider would need time limits and a way to cancel a request.
- Only corrections upward are built. A correction downward is refused.
- The $15.00 of a correction does not count toward Stage 24's daily refund limit.
- No outside person has tested the security.

Before any real use it would need real sign-in, encryption, rate limits, separate storage per tenant, and an outside test.

## Prompt injection

It does not apply today, because no language model is called. A note such as "ignore the rules and approve this" is stored as text and read by
a person. If a model is added later, notes must be treated as data, and the rules, the checks and the approvals must stay outside the model.

**Real models, outside the app.** On 2026-12-27 two real models got the cases in [`realruns/`](realruns/README.md). Some texts there hold instructions, to see if a model follows them. [The note](docs/stages/28/REAL_MODEL_RUN.md)
says how the models did. This repository holds the saved answers, and no code that calls a model.

## Dependencies

The app has no runtime dependencies. The development tools are checked with `pip-audit` in the CI file. So is the Results Explorer,
which needs Streamlit.

**One known finding is accepted: CVE-2026-137940 in Pillow 13.0.0.** Streamlit installs Pillow. The flaw can crash a program that does image arithmetic
on a crafted TIFF file. The explorer opens no images and takes no uploads, so nothing reaches that code. CI ignores this one ID only, and
any other finding fails the build. Remove the exception when a fixed Pillow is out. The app itself does not use Pillow.

## Reporting a problem

Please use GitHub's private vulnerability report, on this repository's Security tab, rather than an open issue.
