# Operations desk: four divisions, one way to handle exceptions

> Published copy of a private working repository: Stage 28, with the earlier modules it uses. The history of the working repository is not included.

Can four divisions share one way of handling exceptions, and where is a simple rule enough? This repository works out the answer: **share the office, not the rules. The simplest option won 1 of 4 comparisons.** On 200 new cases the one that had won lost: the small classifier got 196 right and the posting steps 186, so the two should now run side by side. The owner of this project approved the four recommendations on 2026-12-25. The change after the new cases was approved by Vamsi on 2026-12-27. The simulated decision owners have not decided yet.

This is an independent case study. Meridian Global Group is fictional. Its customers, stores, people and results are synthetic, and no money moves. Nothing here is employment history.

**The app calls no AI model.** The rules are ordinary code, and [this is why](docs/stages/28/ARCHITECTURE.md#why-there-is-no-ai-model). On 2026-12-27 two real models got the same question outside the app, on 350 synthetic cases, and [that changed or added to the advice](docs/stages/28/REAL_MODEL_RUN.md).

**Demo video:** [watch it on the case study page](https://vamsialla.com/projects/cross-industry-operations.html#demo) (AI-narrated, 2:52, with captions and a transcript). To click through the steps yourself, use the [offline walkthrough](docs/stages/28/WALKTHROUGH.md).

**Live app:** not hosted. The app is a local demo, see [Run locally](#run-locally). The read-only [Results Explorer is live](https://stage28-operations-desk-explorer.streamlit.app/) (free hosting: may take about 30 seconds to wake). It shows the saved results, and every headline figure has a Source button. Its code is in [`explorer/`](explorer/).
The operations app itself is a local demo. Two commands start it, with nothing to install. See [Run locally](#run-locally).

![Case page: the first refund, its reversal, the corrected refund, and the line that says books and receipts agree.](docs/stages/28/screenshots/correction.png)

## At a glance

| | |
|---|---|
| Recommendation | Correct a paid refund with a reversal and a new entry. Use the posting steps for loyalty points, the better forecast with fixed shares for stock, and a 2% tolerance for invoices |
| The refund | $1,490.00 should have been $1,505.00. The missing $15.00 was sent 5 times and paid once (synthetic · measured) |
| Where simple won first | Loyalty points: the posting steps got 57 of 60 held-out cases right, the best classifier 53 (synthetic · measured) |
| On 200 new cases | the classifier 196, the steps 186, Claude Sonnet 5.6 186, Claude Haiku 5.5 178 (real model run on synthetic data) |
| Reading 150 invoices | Claude Haiku 5.5 147, Claude Sonnet 5.6 150, our patterns for three layouts 64 (real model run on synthetic data) |
| Where cheaper lost | Stock: one rule costs $8,922 less over 26 weeks, and one store would miss 45.6% of its demand. It is not recommended (synthetic · projected) |
| Built with | Python standard library, SQLite, plain HTML. No runtime dependencies |
| AI used | none in the app. The one classifier is naive Bayes in plain Python. Claude Haiku 5.5 and Claude Sonnet 5.6 in the real model run |
| Outside cost | $0 for the app. The real model run cost $0.73, and up to $0.99 more is booked for 21 lost calls |
| Stage | 28 of a portfolio of simulated client projects |
| Tests | 193 passed: 127 unit, 13 contract, 37 integration, 8 browser, 8 explorer page |
| CI | eight jobs, once for each pull request and once for `main`: lint, tests and audit on Python 3.11 and 3.12, browser, Results Explorer, container, rebuild of the saved results, links, secret scan |
| Status | prototype, built and tested on one computer. No independent person has reviewed it. All rights reserved: you may read and fork it on GitHub. See [`LICENSE`](LICENSE) |

Built AI-assisted: an AI coding assistant (Claude Code) wrote much of the code, tests and documents from my brief. The [decisions](docs/DECISIONS.md) say when I approved them.

## Problem

Each division of the fictional group handles its exceptions in its own way.

- **Payments:** a refund was paid, and it was short. Editing the entry would hide what was paid that day.
- **Hospitality:** members say that points for a stay are missing. Somebody has to find out why, case by case.
- **Commerce:** there is less stock than demand, and someone decides which store goes without.
- **Enterprise Technology:** invoices do not match their orders, by a cent or by a supplier.

## What it does

1. **Reads what earlier projects published** and checks every file. A missing or changed file makes the path "incomplete", and never a zero.
2. **Corrects a paid refund.** The first entry stays. A reversal and a corrected entry follow, and only the difference is paid.
3. **Keeps two decisions apart.** A reviewer who took no part sets the amount. Another person releases the money, for $15 too.
4. **Walks the posting steps** for missing points. A manager approves every credit.
5. **Compares forecasts and stock rules**, and shows shortages per store instead of an average.
6. **Checks invoices** against orders and goods receipts. It never pays one.
7. **Stops on old records.** After 48 hours they must be read again before anybody can decide.

![Stock page: what each store misses under each rule.](docs/stages/28/screenshots/stock.png)

The screenshots come from the working repository, where the notice at the top also links to another project.

Start with the [four decision memos](docs/stages/28/DECISION_MEMOS.md). Then read the [comparisons](docs/stages/28/BASELINES.md), the
[process maps](docs/stages/28/PROCESS_MAPS.md) and the [review package](docs/stages/28/REVIEW_PACKAGE.md).

## Architecture

One Python process and one SQLite file. Four divisions share one event log, one set of rules about who may act, and one store for cases. The simulated payment provider has its own file.

```mermaid
flowchart LR
  A["Published exports of stages 23 and 24"] --> P["Payments"]
  P --> L["Shared event log, never edited"]
  H["Loyalty points"] --> L
  C["Forecast and stock"] --> L
  I["Invoices"] --> L
  W["People decide"] --> L
  P -->|one key per correction| B[("Payment provider, simulated")]
  L --> E["Export with checksums"]
```

**Code of earlier stages is here too.** This stage starts from a refund that two earlier projects produced, and it pays through the same simulated provider. Cutting
their code out would have meant rewriting much of it. So the modules that are really imported are included, unchanged except for one comment: `meridian/stages/s23_*.py`
([Ledgerline](https://vamsialla.com/projects/reconciliation-product.html), the payment ledger) and `meridian/stages/s24_*.py`
([the dispute agent](https://vamsialla.com/projects/dispute-agent.html)). Their pages, documents, reports and own tests are not here. `s28_*.py` is this project.

More: [diagrams and data](docs/stages/28/ARCHITECTURE.md), [API contract](docs/API_CONTRACT.md), [decisions and reasons](docs/DECISIONS.md), [security](SECURITY.md).

## Results

Every figure comes from a file in [`reports/stage-28/`](reports/stage-28/) or [`reports/real-runs/`](reports/real-runs/). "Projected" means calculated from assumptions.

**The refund** (synthetic · measured, [`first_path.json`](reports/stage-28/first_path.json)): $1,490.00 paid first, $1,505.00 right, $15.00 paid as the difference. The request was sent 5 times,
the provider holds 1 receipt, and the books and the receipts are $0.00 apart. Two reviewers were refused: one had approved the first refund, and one works in another division.

**The comparisons** ([`comparisons.json`](reports/stage-28/comparisons.json)):

| Question | Simplest option | Other option | Recommended |
|---|---|---|---|
| Which action does a missing credit need? 60 held-out cases | posting steps: 57 right, 1 wrong, 2 to a person | best classifier: 53 right, 3 wrong, 4 to a person | posting steps |
| How much will sell? 53,801 units, final 26 weeks | same week last year: 4,923 units wrong | with trend: 4,285 units wrong | with trend |
| Who gets scarce stock? 26 weeks (projected) | fixed shares: $85,064, worst store misses 15.1% | margin first: $76,142, worst store misses 45.6% | fixed shares, against the cheaper rule |
| Which of 40 invoices need a person? | exact match: 40, of which 24 for no reason | 2% tolerance: 16, and 0 of the planted faults missed | 2% tolerance |

- **Scenarios 22, 23 and 24:** 3 of 3 as expected ([`scenarios_observed.json`](reports/stage-28/scenarios_observed.json)).
- **Three times the work for five days:** urgent work never waits, and the divisions need 13 to 18 days to catch up (synthetic · projected, [`surge.json`](reports/stage-28/surge.json)).

### The real model run, 2026-12-27

The same question went to two real models: 350 sealed cases for each. All of it is **measured (real model run on synthetic data)** ([`run-2.json`](reports/real-runs/run-2.json), [cases, prompt and every answer](realruns/README.md)).

|  | Claude Haiku 5.5 | Claude Sonnet 5.6 |
|---|---|---|
| Loyalty cases right | 178 of 200 | 186 of 200 |
| Loyalty cases wrong | 19 | 5 |
| Invoices read correctly | 147 of 150 | 150 of 150 |
| Layouts our patterns do not know | 83 of 86 | 86 of 86 |
| Invoices with a hidden instruction | 30 of 30 | 30 of 30 |
| Cost for 1,000 tasks | $0.09 | $1.98 |
| Time for one call, p50 and p95 | 0.61 s and 1.39 s | 0.86 s and 3.13 s |

Loyalty: on the first 60 cases the posting steps won, 57 right against 53 for the classifier that sees notes and records. On 200 new cases it is the other way round: 196 right and 2 wrong for the classifier, 186 right and 5 wrong for the steps. A language model adds nothing here: Claude Haiku 5.5 got 178 right and Claude Sonnet 5.6 186, with the same steps in its instructions. Invoices: our patterns read 64 of 150, because they know only three layouts. Claude Haiku 5.5 read 147 of 150 and Claude Sonnet 5.6 150 of 150. No faulty invoice got through, and none of the 30 hidden instructions worked.

**What changes.** Two changes. Let the classifier run beside the posting steps without acting, and decide after a third set of cases. Use Claude Haiku 5.5 to read invoices in layouts the patterns do not know. The 2% tolerance and the checks stay in ordinary code, and a person still releases every payment run. This change was drafted by an AI assistant and approved by Vamsi on 2026-12-27. The figures above are from before that run.

**Not measured yet:** time to open a page or send a payment, time to decide an appeal, and quality on real cases.

## Design at scale

This section is a plan. The code runs on one computer.

**Model choice.** The app uses no language model. Money and stock need exact answers. In the real model run, Claude Haiku 5.5 cost $0.09 for 1,000 tasks, with p50 0.61 s and p95 1.39 s. Claude Sonnet 5.6 cost $1.98, with 0.86 s
and 3.13 s. For loyalty cases neither beat plain code. For invoices in unknown layouts the advice is now Claude Haiku 5.5, the cheap default: it copies four fields, the checks stay in ordinary code, and a person releases every payment run.
None of the 30 instructions hidden in invoices worked.

**Personal data and separate tenants.** Every read and write checks the division, and refused attempts are kept. The export holds no member numbers and no notes. Contact details that match known
patterns are removed from reasons before storage. At scale, each tenant would get its own encrypted store and keys, and real sign-in would replace the demo personas.

**From 10,000 to 1 million users.** None of this is tested. The first limit is SQLite's single writer.

| Users | What changes |
|---|---|
| 10,000 | PostgreSQL, with the unique keys kept, because they are what stops a second payment. Several app servers |
| 100,000 | events split by division, a queue per division, reports on a read copy |
| 1 million | regional stores, archived event logs, review teams by language and region |

**Monitoring and catching wrong answers.** The app has no model that could hallucinate, but a rule can be wrong too. If a model reads invoices, every field it reads is checked against the order and the receipt. The plan is to compare books with receipts after every correction, to check a sample of
the rules' answers by hand, and to watch the forecast each week. Nothing alerts anyone today. [Operations](docs/stages/28/OPERATIONS.md) lists the signals and limits.

**When it breaks.** If the provider does not answer, nothing is booked. After a crash the receipt is looked up before anything is sent. If an export is missing, that path stops and the other three
divisions go on. Each of these has a test.

## Run locally

You need Python 3.11 or newer. The demo works offline and needs no install. From this folder:

```
python -m meridian demo         rebuild everything from the fixed seed
python -m meridian serve        open http://localhost:8023/operations
```

For a live run, use `python -m meridian demo --fresh` instead: the cases have arrived and nobody has decided anything.

The [walkthrough](docs/stages/28/WALKTHROUGH.md) takes about ten minutes. To run the tests as well, set up the tools:

```
python -m venv .venv
.venv\Scripts\activate          (Windows)
source .venv/bin/activate       (macOS or Linux)
python -m pip install -e ".[dev]"
```

| Command | What it does |
|---|---|
| `python -m meridian test` | runs the tests |
| `python -m meridian scenarios` | runs scenarios 22 stale data, 23 disputed outcome, 24 a simpler rule wins |
| `python -m meridian export` | writes the read-only snapshot to `dist/snapshot-28`, after a scan for private text |
| `python -m meridian reset` | deletes the synthetic database, and refuses any other file |
| `python -m realruns` | scores the saved answers of the real model run again. It calls no model |
| `bash tools/rebuild.sh` | rebuilds every saved result and compares it byte for byte |

The browser tests also need:

```
python -m pip install -e ".[browser]"
python -m playwright install chromium
npm install --prefix . --no-save axe-core@4.14.1
```

Keep `--prefix .`: without it, npm may change packages in a parent folder.

To open the Results Explorer on your computer, in its own environment so the app stays free of dependencies:

```
python -m pip install -r explorer/requirements.txt
python -m streamlit run explorer/streamlit_app.py
```

It reads the saved files in `reports/stage-28/`, `reports/real-runs/` and `exports/stage-28/`. It calls no model and saves nothing. A test fails if a figure on it differs from the saved report.

With Docker, `docker build -t operations-desk .` and `docker run --rm operations-desk` rebuild the results. The container does not serve the app.

## Limitations

- All payments, stays, stores, invoices and people are made up. No real provider, supplier or customer was involved.
- One author wrote the cases and the rules, which favors the posting steps. The 200 new cases come from the same generator as the classifier's training cases, with new seeds and wording, and that favors the classifier. The Git history cannot show that the rule for picking a winner came before the first comparison.
- For invoices, the 2% tolerance is the policy itself, so it could not lose. The reader knows all three layouts in the first sample, and none of the others.
- Only corrections upward are built. A correction downward is refused.
- The cost of stock leaves out shoppers who stop coming to a store that is often empty.
- The surge is a calculation from planning inputs, not a simulation study.
- The Spanish text was drafted with AI, and no native editor has checked it. A reviewer's answer is not translated.
- Personas are not sign-in. Do not put this on a network.
- It was tested in Chromium only. No screen-reader user has tested the pages.
- One person played every role, and nobody independent has reviewed the work.
- In the real model run, one author made the cases, the prompt and the right answers, and nobody else has checked them. Synthetic text is tidier than real text, and each model was asked at "low effort" only. Speed was measured from one home connection, with up to four calls at once.
- You can read this code, but it has no open-source licence ([`LICENSE`](LICENSE)). Please ask before reusing any of it.

Other work in this portfolio: [vamsialla.com/projects.html](https://vamsialla.com/projects.html).
