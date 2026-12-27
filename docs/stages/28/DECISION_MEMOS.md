# Four decision memos

> Independent case study on a fictional company. All data is synthetic. People and approvals are simulated.

**Later:** real models were asked the same question on 2026-12-27, and that changed or added to the advice: [what they did](REAL_MODEL_RUN.md). This page shows the result from before that run.

**Status: Recommendation approved by the owner of this project on 2026-12-25. The simulated approver has not decided yet, and no independent person has reviewed it.**

## DEC-280001: How do we correct a refund that was already paid?

**Correct with a reversal and a new entry, and approve the difference separately.** The first refund was $1,490.00. The right amount was $1,505.00, so $15.00 was paid. The same request was sent 5 times and the provider holds 1 receipt for it.

| Option | Decision | Why |
|---|---|---|
| Keep the first entry, add a reversal and a corrected entry, and pay only the difference | Chosen | Anybody can follow the money from the first refund to the balance. |
| Change the first entry | Not chosen | The books would no longer show what was paid that day. |
| Pay the full corrected amount again | Not chosen | The customer would receive $2,995.00 in total. |

- **Disagreement (simulated):** The payments operator found two separate people too slow for a small amount. The answer: the person who decides what is right must not also release the money, whatever the amount.
- **For customers:** The customer gets the missing amount and a written reason.
- **We go back if:** Any second receipt for one correction, or a balance that does not match the receipts: stop corrections and check by hand.
- **Who:** recommended by Payments analyst (simulated), decided by Head of Payments Operations (simulated), run by Payments operator (simulated)
- **Evidence:** EV-280001, EV-280011. Review on 2027-04-07

## DEC-280002: Should a classifier decide which missing credits to post?

**Use the posting steps. Do not use the classifier.** On the same 60 held-out cases. 1 wrong and 57 right of 60.

| Option | Decision | Why |
|---|---|---|
| Posting steps, and a manager approves each credit | Chosen | 57 of 60 right, 1 wrong, 2 to a person. |
| A classifier suggests, and a manager approves each credit | Not chosen | With notes and records: 53 right, 3 wrong, 2 of them credits nobody should get. |
| The classifier posts credits alone | Not chosen | A credit changes a guest's balance, so a person approves it whatever the score. |

- **Disagreement (simulated):** The loyalty lead wanted the classifier to post clear cases alone, to shorten the queue. The answer: a manager still approves every credit.
- **For customers:** A member gets a reason that names the step that failed.
- **We go back if:** More than 5 wrong actions in 100 checked cases, or one credit posted without approval.
- **Who:** recommended by Loyalty analyst (simulated), decided by Loyalty Operations Lead (simulated), run by Loyalty desk (simulated)
- **Evidence:** EV-280002, EV-280003, EV-280004, EV-280012. Review on 2027-04-07

## DEC-280003: Who gets the stock when there is not enough?

**Use the forecast “last year with trend”. Keep fixed shares for now.** Margin first won the comparison on cost: $8,922 over 26 weeks (synthetic · projected). We advise against it, because that is $343 a week for a store that would miss 45.6% of its demand. For the forecast: 4,320 units wrong in the weeks used to choose, 4,285 in the final weeks, of 53,801 sold.

| Option | Decision | Why |
|---|---|---|
| Keep fixed shares, with the better forecast | Chosen | Station goes short on 15.1% of its demand, and not on 45.6%. |
| Margin first, with a minimum for every store | Not chosen | Cheaper by $8,922 over 26 weeks, but Station loses 45.6% of its demand. |

- **Disagreement (simulated):** The store replenishment desk wanted margin first at once, because it costs less. The answer: the comparison leaves out customers who stop coming to a store that is often empty.
- **For customers:** Shoppers in every store find some stock. Shortages are shown per store and never netted against leftovers.
- **We go back if:** The forecast is worse than last year's sales for 8 weeks in a row: go back to last year's.
- **Who:** recommended by Demand analyst (simulated), decided by Supply Planning Lead (simulated), run by Store replenishment desk (simulated)
- **Evidence:** EV-280007, EV-280008, EV-280009, EV-280010, EV-280013. Review on 2027-04-07

## DEC-280004: Which invoices need a person?

**Use the 2% tolerance, and let a person release every payment run.** 0 wrong and 40 right of 40. The sample is made of three layouts that the reader knows, so a perfect score here says little about real invoices.

| Option | Decision | Why |
|---|---|---|
| Pass within 2% of the order, everything else to a person | Chosen | 16 of 40 need a person, 0 faults missed. |
| Pass only an exact match | Not chosen | 24 invoices would wait for a person for no reason. |
| Pay matched invoices with nobody releasing the payment | Not chosen | Money leaves only when a person releases it. |

- **Disagreement (simulated):** The accounts payable desk wanted a missing goods receipt to pass below a small amount. The answer: a missing receipt is how a false invoice looks.
- **For customers:** A supplier hears which field is wrong, and not only that the invoice was refused.
- **We go back if:** One paid invoice with a wrong supplier or order: every invoice goes to a person again.
- **Who:** recommended by Accounts payable analyst (simulated), decided by Shared Services Lead (simulated), run by Accounts payable desk (simulated)
- **Evidence:** EV-280005, EV-280006, EV-280014. Review on 2027-04-07
