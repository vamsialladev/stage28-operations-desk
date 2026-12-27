# Review package

What to inspect, and what is not proven. The company is fictional, all data is synthetic and all roles are simulated.

**Independent review: pending.** The owner approved [the four recommendations](DECISION_MEMOS.md) on 2026-12-25. That is not an independent review. The technical choices,
D-61 to D-66, were drafted by an AI coding assistant, and the owner has not gone through them one by one.

| Area | What to read | What backs it up | Not proven |
|---|---|---|---|
| Business | [Decision memos](DECISION_MEMOS.md), [baselines](BASELINES.md) | `test_simple_rule_wins`, `test_forecast_against_explicit_baseline`, `test_the_final_weeks_have_no_part_in_the_choice` | that any of this holds on real cases. One author wrote the cases and the rules |
| Payments | [Architecture](ARCHITECTURE.md#correct-a-refund-that-was-already-paid) | `test_corrected_payment_adds_up_and_the_first_entry_stays`, `test_duplicate_correction_pays_once`, `test_the_person_who_set_the_amount_cannot_release_the_money`, `test_corrected_payment_traced_from_appeal_to_balance` | a real provider. A correction downward is refused, not built |
| Stage 24 | [D-63](../../DECISIONS.md#stage-28-operations) | `test_stage24_accepts_an_approved_correction_and_still_stops_for_a_strange_receipt` | the $15.00 does not count toward Stage 24's daily limit |
| Access | [Security](../../../SECURITY.md) | `test_tenant_isolation`, `test_customers_see_their_own_case_and_no_staff_names`, `test_api_roles_and_divisions` | sign-in. Anyone at this computer can pick any person |
| Operations | [Operations](OPERATIONS.md) | `test_scenarios_22_23_24`, `test_surge_protects_high_impact_cases` | speed, load, alerts and night cover |
| Pages | [Walkthrough](WALKTHROUGH.md) | `test_the_whole_correction_in_the_browser`, `test_a_manager_posts_points_with_the_keyboard_only`, `test_operations_pages_pass_axe` | screen-reader use, browsers other than Chromium, the Spanish text by a native editor |

Scenarios: 3 of 3 (synthetic · measured, [scenarios_observed.json](../../../reports/stage-28/scenarios_observed.json)). The winner expected in scenario 24 was written into its file after
the first comparison. That file guards the result. It did not predict it.

## For a human reviewer

1. Follow the [walkthrough](WALKTHROUGH.md) and try to get $15.00 paid twice.
2. Try to set the amount and release the money as the same person.
3. Read [DEC-280003](DECISION_MEMOS.md). Would you also turn down the cheaper stock rule?
4. Pick three figures in [the baselines](BASELINES.md) and find them in `reports/stage-28/`.
