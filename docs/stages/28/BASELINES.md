# Baselines

> Independent case study on a fictional company. All data is synthetic. People and approvals are simulated.

**Later:** real models were asked the same question on 2026-12-27, and that changed or added to the advice: [what they did](REAL_MODEL_RUN.md). This page shows the result from before that run.

**The simplest option won in 1 of 4 comparisons: loyalty. It lost in demand, stock, invoices.**

For loyalty and invoices, an option must get 70% right. Then the fewest wrong answers win, then the most right ones, and a tie goes to the simpler option. The forecast is chosen by the fewest units wrong, and the stock rule by the lowest cost. The author wrote this down before the first comparison ran. The Git history cannot show that, because the rule and the results were committed together.

## Which action does a missing credit need?

| Option | Cases | Right | Wrong | To a person |
|---|---|---|---|---|
| posting steps | 60 | 57 | 1 | 2 |
| classifier on notes | 60 | 35 | 18 | 7 |
| classifier on notes and records | 60 | 53 | 3 | 4 |

Winner: **posting steps**. 1 wrong and 57 right of 60.

## Which invoices need a person?

| Option | Cases | Right | Wrong | To a person |
|---|---|---|---|---|
| exact match | 40 | 16 | 24 | 40 |
| 2% tolerance | 40 | 40 | 0 | 16 |

Winner: **2% tolerance**. 0 wrong and 40 right of 40.

The loyalty options got the same held-out cases. For invoices the tolerance is the policy itself, so it could not lose. That table only shows what a stricter rule would cost.

## How much will each product sell?

| Option | Units wrong, weeks used to choose | Units wrong, final 26 weeks |
|---|---|---|
| same week last year | 4,864 | 4,923 |
| last year with trend | 4,320 | 4,285 |

53,801 units were sold in the final weeks. Winner: **last year with trend**.

## Who gets the stock when there is not enough?

| Option | Units short | Units left over | Cost (projected) | Harbor: demand not met | Hillside: demand not met | Station: demand not met |
|---|---|---|---|---|---|---|
| fixed shares | 6,890 | 1,807 | $85,064 | 12.9% | 10.8% | 15.1% |
| margin first | 7,142 | 2,059 | $76,142 | 4.9% | 5.3% | 45.6% |

Winner on cost: **margin first**. The memo advises against it, because of who pays for it.

## Three times the work for five days (projected)

| Division | Normal day | Capacity | Waiting after five days | Urgent work waiting | Days to catch up |
|---|---|---|---|---|---|
| Commerce & Operations | 200 | 240 | 1,800 | 0 | 18 |
| Enterprise Technology | 60 | 80 | 500 | 0 | 13 |
| Financial Services | 120 | 150 | 1,050 | 0 | 16 |
| Hospitality | 40 | 50 | 350 | 0 | 16 |
