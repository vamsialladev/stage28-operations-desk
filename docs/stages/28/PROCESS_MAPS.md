# Process maps

> Independent case study on a fictional company. All data is synthetic. People and approvals are simulated.

## Payments: correct a refund that was already paid

```mermaid
flowchart LR
  a["Customer appeals"] --> b{"Reviewer who took no part"}
  b -->|keep| k["Reason to the customer"]
  b -->|correct| c["Right amount set, nothing paid"]
  c --> d{"Another person approves the difference"}
  d --> e["Operator sends it"]
  e --> f{"Receipt there already?"}
  f -->|yes| g["Book from the receipt"]
  f -->|no| h["Check again, pay once"] --> g
  g --> i["Reversal and corrected entry"]
```

## Loyalty: missing points

```mermaid
flowchart LR
  a["Claim"] --> b{"Number right?"} -->|yes| c{"Rate earns points?"} -->|yes| d{"Inside the window?"} -->|yes| e{"Posting time over?"} -->|yes| f{"Job log"}
  b -->|no| b1["Correct the number"]
  c -->|no| x["Explain why not"]
  d -->|no| x
  e -->|no| w["Wait"]
  f -->|failed| g{"Manager approves"} --> h["Post once"]
  f -->|missing or fine| p["A person looks"]
```

## Stock: less than demand

```mermaid
flowchart LR
  a["Sales, up to 4 weeks ago"] --> b["Forecast"] --> c["Supply, 90% of it"] --> d["Fixed shares per store"] --> e["Short and left over, per store"]
```

## Invoices

```mermaid
flowchart LR
  a["Invoice"] --> b{"Readable?"} -->|yes| c{"Order, supplier, amount within 2%, goods arrived?"}
  b -->|no| p["A person decides"]
  c -->|all yes| m["Matched, a person releases the payment"]
  c -->|any no| p
```
