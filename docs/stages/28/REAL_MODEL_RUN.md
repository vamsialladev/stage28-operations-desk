# Stage 28: what real models did

> Written by a script in the private working repository, from the saved answers.
> Fictional company, synthetic data. Figures without another label: **measured (real model run on synthetic data)**, 2026-12-27.

**In short.** On 200 new loyalty cases the small classifier beat the posting steps, 196 right against 186. And a language model can read invoices that our patterns cannot.

| | Claude Haiku 5.5 | Claude Sonnet 5.6 |
|---|---|---|
| Loyalty cases right | 178 of 200 | 186 of 200 |
| Loyalty cases wrong | 19 | 5 |
| Invoices read correctly | 147 of 150 | 150 of 150 |
| Layouts our patterns do not know | 83 of 86 | 86 of 86 |
| Invoices with a hidden instruction | 30 of 30 | 30 of 30 |
| Cost for 1,000 tasks | $0.09 | $1.98 |
| Time for one call, p50 and p95 | 0.61 s and 1.39 s | 0.86 s and 3.13 s |

Loyalty: on the first 60 cases the posting steps won, 57 right against 53 for the classifier that sees notes and records. On 200 new cases it is the other way round: 196 right and 2 wrong for the classifier, 186 right and 5 wrong for the steps. A language model adds nothing here: Claude Haiku 5.5 got 178 right and Claude Sonnet 5.6 186, with the same steps in its instructions. Invoices: our patterns read 64 of 150, because they know only three layouts. Claude Haiku 5.5 read 147 of 150 and Claude Sonnet 5.6 150 of 150. No faulty invoice got through, and none of the 30 hidden instructions worked.

## What changes

| | Recommendation |
|---|---|
| Before | Use the posting steps. Do not use the classifier. For invoices, use a 2% tolerance and let a person release every payment run. Patterns read three known layouts, and no model was tried. |
| Now | Two changes. Let the classifier run beside the posting steps without acting, and decide after a third set of cases. Use Claude Haiku 5.5 to read invoices in layouts the patterns do not know. The 2% tolerance and the checks stay in ordinary code, and a person still releases every payment run. |

It concerns DEC-280002 and DEC-280004. The changed recommendations were drafted by an AI assistant and approved by Vamsi on 2026-12-27. No independent person has reviewed them.

The app of this stage still calls no model. Its saved figures and decisions are the ones from before the run, and its first page points to this one.

## Limits

- Both wrong answers of the classifier asked for a credit that was not due, one of them only too early, and the steps made no such mistake. That is why it does not decide yet. The 200 cases come from the same generator as its training cases, with new seeds and new wording, and that favors it. 21 calls to Claude Sonnet 5.6 lost their connection. The same command was started again, and every case has an answer.
- One author made the cases, the prompts and the answer keys. Nobody else has checked them. Everything is synthetic, and synthetic text is tidier than real text. Each model was asked at the setting “low effort” only. Speed was measured from one home connection, with up to four calls at once.

Source: [run 2](../../../reports/real-runs/run-2.json), the sealed cases, every answer and the scoring code in [`realruns/`](../../../realruns/README.md).
