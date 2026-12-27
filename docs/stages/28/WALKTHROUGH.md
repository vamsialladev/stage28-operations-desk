# Offline walkthrough

Meridian Global Group is fictional and the data is synthetic. No money moves. Everything runs on your computer with Python 3.11 or newer. It needs no internet,
account or key.

You will correct a refund that was already paid, post missing loyalty points, and send an invoice back. Allow about ten minutes.

## Start

From the repository folder. The first command rebuilds what the earlier stages published, and stops before anybody has worked a case here.

```powershell
python -m meridian demo --fresh
```

```powershell
python -m meridian serve
```

When a step names a person, open http://localhost:8023/operations, pick them under **Viewing as** and press **Switch**. Then open the address in the step.
After each button, press **Show the updated page**. A customer may not open the operations page: it says so, and still lets you switch.

## 1. The customer appeals (1 minute)

As **Fernhill Bakery**, open http://localhost:8023/operations/appeal/en/CASE-000002. The page says $1,490.00 was refunded. Enter `15.00` as the bank fee, write
what happened and press **Send appeal**. The same page exists in Spanish: press **Español**.

## 2. A reviewer who took part is refused (1 minute)

As **Reviewer B**, open http://localhost:8023/operations/case/CASE-000002. Reviewer B approved the first refund, so the page offers no form. The server refuses the
request as well (`test_reviewer_took_no_part`).

## 3. Set the right amount (1 minute)

As **Reviewer A**, open the same case. Enter `1505.00`, give a reason and press **Save**. Nothing has been paid yet. Reviewer A gets no button to
release the money.

## 4. Release and send the difference (2 minutes)

1. As **Risk officer**, open the case. The page asks for one exact amount: **Approve paying $15.00**. Press **Approve**.
2. As **Agent operator**, open the case and press **Send**.

The page now shows three entries: the first refund of -$1,490.00, its reversal of $1,490.00, and the corrected refund of -$1,505.00. The total is -$1,505.00, and the
page says **The books and the receipts agree.**

## 5. Post missing points (2 minutes)

1. As **Hospitality analyst**, open http://localhost:8023/operations/case/CASE-280003. The last step, the posting job, is broken. Press **Ask**.
2. As **Hospitality reviewer**, open the case and press **Approve and post**. The points are posted once.

Then open **Loyalty**. The table shows the posting steps against two classifiers on the same 60 held-out cases.

## 6. Send an invoice back (1 minute)

As **Shared services lead**, open http://localhost:8023/operations/case/CASE-282011. The order is with another supplier. Give a reason and press **Send back**.

## 7. See all four decisions (2 minutes)

Open http://localhost:8023/operations. Read **Who gets the stock when there is not enough?** The recommendation goes against the cheaper option, and says why.

## Reset

Press Ctrl+C, then run `python -m meridian reset` and `python -m meridian demo`. That plays the whole story and gives the same files each time. For the stress cases (stale
data, disputed outcome, a simpler rule wins), run `python -m meridian scenarios`.

## If something goes wrong

| You see | Do this |
|---|---|
| "Stage 28 has already run on this database" | Run `python -m meridian demo --fresh` again |
| "There is no page at this address", or a page says you may not see it | Switch to the person named in the step |
| "The records behind this case were read ... hours ago" | Press **Read again** on the case |
| The port is in use | Add `--port 8030` to `serve`, and use that number in the address |
