# Architecture

Meridian Global Group is fictional. All data is synthetic, the payment provider is simulated and no money moves.

Four divisions share one event log, one set of rules about who may act, and one store for cases. Each has its own list of allowed events and its own decision
rule. The code is in `meridian/stages/s28_*.py`, and the decisions are [D-61 to D-66](../../DECISIONS.md#stage-28-operations).

## Why there is no AI model

**Later, on 2026-12-27, two real models were asked this stage's question:** [what they did, and what changes](REAL_MODEL_RUN.md). The app still calls none.

| Step | What it needs | What we use |
|---|---|---|
| Correct a refund, add up the balance | the exact cent | Arithmetic on the entries |
| Which action a missing credit needs | the first broken step | Posting steps. A small classifier (naive Bayes, plain Python) was tested against them and lost: 53 of 60 right, against 57 ([BASELINES.md](BASELINES.md)) |
| Forecast demand | last year's sales and the trend | A calculation |
| Share scarce stock | whole units that add up to the supply | A stated rule |
| Read an invoice | four fields | Patterns for three known layouts. Anything else goes to a person |

No hosted language model was part of this comparison. Two were tested on 2026-12-27, beside the app ([result](REAL_MODEL_RUN.md)). They added nothing on loyalty, and they read invoices in unknown layouts.

## Context

```mermaid
flowchart LR
  s23["Stage 23 export<br/>dispute, first decision"] --> pay
  s24["Stage 24 export<br/>approval, receipt"] --> pay
  subgraph app["Operations office, on this computer only"]
    pay["Payments"] --> log["Shared event log<br/>rules per division"]
    loy["Loyalty credits"] --> log
    dem["Demand and stock"] --> log
    inv["Invoices"] --> log
  end
  people["People decide exceptions"] --> log
  pay -->|one key per correction| prov[("Simulated provider<br/>shared with Stage 24")]
  log --> out["Export with checksums<br/>read-only snapshot"]
```

## Correct a refund that was already paid

```mermaid
sequenceDiagram
  participant C as Customer
  participant R as Reviewer
  participant K as Second person
  participant O as Operator
  participant S as Server
  participant P as Provider
  C->>S: appeal: a $15.00 bank fee is missing
  R->>S: right amount is $1,505.00
  S->>S: refuse if they took part before, or if the records are 48 hours old
  K->>S: approve paying $15.00
  S->>S: refuse if they set the amount
  O->>S: send
  S->>S: save the intent and put the payment on the shared list
  S->>P: is there a receipt for this key?
  alt no receipt
    S->>S: check approval and records again, under the write lock
    S->>P: pay $15.00
  end
  P-->>S: receipt
  S->>S: reversal and corrected entry, saved only if books equal receipts
  O->>S: send again
  S-->>O: the first receipt, nothing paid
```

The shared list matters. Stage 24 stops its agent when it finds a second receipt for one case. A correction is a second receipt, so the exact payment is written down
first, in `approved_payments`. Stage 24 accepts only an exact match, and stops for anything else
(`test_stage24_accepts_an_approved_correction_and_still_stops_for_a_strange_receipt`).

## Data

| Table | Holds | Can it be edited? |
|---|---|---|
| `ops_cases` | one row per case, with its division | No |
| `ops_events` | every step, with who did it | No |
| `ops_snapshots` | what was read about a case, when, and until when it counts | No. A new reading is a new row |
| `ops_refusals` | attempts to open another division's case | No |
| `s28_corrections` | reversal and corrected entry | No. Unique per round and per receipt |
| `s28_credits` | points posted | No. Unique per case |
| `approved_payments` | payments that a stage approved outside Stage 24's ledger | No |

## What comes in and goes out

- **In:** the exports of Stages 23 and 24, checked against their checksums. If a file is missing or changed, the payment path says "incomplete" and shows no amount.
  The other three divisions go on (`test_invalid_input_and_failed_dependency`).
- **Out:** eight files in [`exports/stage-28/`](../../../exports/stage-28/), listed in the [API contract](../../API_CONTRACT.md#stage-28-operations).

## Methods we did not build

The assignment for this stage lists more methods. None of these is implemented, and none is claimed.

| Method | The decision it could change | What would have to be shown first |
|---|---|---|
| Causal inference | whether a better forecast raises sales | a comparison of stores with and without it |
| Recommendations | which product to offer when one is out | that shoppers accept the substitute |
| Simulation study | how many people a surge needs | arrival data. Our surge is a calculation from planning inputs |
| Inference on a device, federated learning | whether stores can forecast without sending sales away | that central data is not allowed or too slow |
| Physical AI | shelf counting | that counts are wrong often enough to pay for it |
