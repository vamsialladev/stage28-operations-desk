# Operations

Meridian Global Group is fictional and the data is synthetic. This runs on one computer. No service level is promised to anyone.

## Targets and measurements

The targets are proposals for a pilot.

| Objective | Target | Measured |
|---|---|---|
| Second payments for one correction | 0 | 0 in the demo run: sent 5 times, 1 receipt (synthetic · measured, [first_path.json](../../../reports/stage-28/first_path.json)) |
| Books equal to receipts after a correction | always | yes, $1,505.00 on both sides (the same file) |
| Points posted without a manager | 0 | 0 in [scenario 24](../../../reports/stage-28/scenarios_observed.json) |
| Decision on records older than 48 hours | 0 | refused in scenario 22, allowed after reading again |
| Time to open a page or send a payment | not set | not measured yet |
| Time to decide an appeal | not set | not measured yet |

## What to watch

Nothing alerts anyone today. The limits are proposals.

| Signal | Where | Act when |
|---|---|---|
| Books against receipts | the case page | they differ: stop corrections and check by hand |
| Payments sent, answer unknown | **Payments** page | any is older than one hour: send again, which looks for the receipt first |
| Wrong actions from the posting steps | a hand check of 100 cases | more than 5 are wrong |
| Forecast against last year's sales | recalculate each week | it is worse for 8 weeks in a row |
| Demand not met, per store | **Stock** page | one store is far above the others |
| Refused attempts on another division's case | table `ops_refusals`. No page shows it yet | the same person comes back |

## When something fails

| What happens | What the app does | Test |
|---|---|---|
| The same payment is sent again, or by two workers at once | the first receipt comes back | `test_duplicate_correction_pays_once` |
| The same key with another amount | 409, nothing paid | `test_same_key_other_amount_refused` |
| The provider paid and our worker died | the receipt is found and booked | `test_crash_after_the_provider_paid_is_booked_from_the_receipt` |
| The provider does not answer | nothing is booked, and nobody may change the ruling meanwhile | `test_no_new_ruling_while_the_provider_may_have_paid` |
| The records change between approval and payment | no payment. The reviewer looks again | `test_appeal_after_records_change_between_check_and_write` |
| The records are too old | no decision until they are read again. The old reading is kept | `test_stale_data_blocks_action_then_recovers`, `test_old_or_changed_records_block_loyalty_and_invoices` |
| A loyalty or invoice record changes after the check | the case cannot be decided here. A person looks at the source. This version does not check again | `test_old_or_changed_records_block_loyalty_and_invoices` |
| The approval runs out | it can be given again | `test_an_approval_runs_out_and_can_be_renewed` |
| An export of Stage 23 or 24 is missing or changed | the path is "incomplete", never zero | `test_invalid_input_and_failed_dependency` |
| An invoice cannot be read | it goes to a person. Nothing is guessed | `test_invoice_vs_po_flags_missing_evidence` |

## Three times the work for five days

Urgent work, 20% of what arrives, goes first and fits in every division. The rest waits. With 25% overtime afterwards, it takes 13 to 18 days to catch up
(synthetic · projected, [surge.json](../../../reports/stage-28/surge.json)). This is a calculation from planning inputs, not an observation.

## Back up, restore and roll back

- **Demo data** needs no backup. `python -m meridian demo` rebuilds it.
- **Restoring a copy of the database** was not tested for this stage. Stage 24's drill R6 covers the shared database and the provider's receipts.
- **Corrections:** stop approving them. Entries that were booked stay, because nothing is ever edited.
- **The software:** revert the merge commit. Stage 24 would then stop its agent at the receipt of any correction already paid, which is the safe side. Rebuild the demo
  database after a revert.
