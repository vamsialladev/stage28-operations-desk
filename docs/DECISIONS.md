# Decisions

How this repository was built, and why. The simulated business decisions are separate records, in `exports/stage-28/decisions.json`.

An AI coding assistant (Claude Code) drafted these. The owner approved D-01 to D-06, D-19 and D-23 on 2026-12-21, and decided D-75 on 2026-12-25. No review of
D-56 to D-60 is on record. The part about this stage says what the owner has reviewed there. Numbers follow the private working repository, so there are gaps. The missing ones are about other stages.

## Core

**D-01. Standard library only, one process, one SQLite file.** The app has no runtime dependencies. A reader can run it
offline with Python alone. The cost is a hand-written router and HTML templates. Revisit if a second service or more
than one writer is needed.

**D-02. State is the last event, never a separate field.** A restart recovers every case from the log. Database triggers
refuse edits and deletions on the append-only tables. The cost is that listing cases needs a join.

**D-03. Money is whole cents, rounded once, half away from zero.** Ratios stay exact until display. This keeps the two
$5,250 results equal instead of nearly equal.

**D-04. A simulated clock.** Nothing in the demo reads the real time, so two runs give identical files. Speed is the
exception. It is measured by `bench` and kept in its own report.

**D-05. Personas, not sign-in.** The app has a fixed list of identities to show who may do what, and each stage adds its own. This is not authentication, so
the server binds to this computer only and refuses any other host name.

**D-06. The manifest names the last commit that changed an input.** An export cannot contain the hash of the commit that
stores it. `code_dirty` says whether uncommitted changes were present.

**D-19. Notes are redacted before they are stored.** Email addresses, account numbers and phone numbers are removed first, so
they never reach the log or the exports. It works by pattern and can miss unusual formats.

**D-23. The snapshot is scanned before it is written.** Any finding blocks the whole export. The scan is pattern-based, so a
person should still read public files.

## Code that several stages share

**D-56. One list of stages.** The commands, server, snapshot and CI named Stages 23 and 24 one by one. Eight more stages would have edited the same lines, often
at the same time. A new stage now adds one entry to `meridian/stages/index.py` and its own files. We did not build a plugin system that finds stages
by itself: a list is easier to read, and the order matters, because each stage reads what earlier ones exported.

**D-57. The shared levers live in a child of the baseline.** A funding cut and a vendor price rise must change several stages under one scenario ID. The baseline
holds Ledgerline's assumptions and is never edited, so `SCN-FY27-GROUP` is its child. It must keep the baseline's seed, period, currency and boundary.

**D-75. Four statuses, and a note for made-up inputs.** A status is measured, projected, target or unverified. A planning input that somebody made up is
"unverified" with the note "assumption". It is not a fifth status. The publication scan lets "unverified" into a public file only with that note, in every file type.
Any other unverified figure still stops the snapshot. The owner decided this on 2026-12-25.

**D-58. One evidence ID holds one result.** `store` used to replace a record that had changed, which could turn an invalidated result back into a current
one. Now a new result needs a new ID. The demos rebuild from an empty database, so nothing else had to change.

**D-59. The group office is a tenant of its own.** Governance, assurance and the board belong to no division. Their people read published exports. The server
refuses them any division's case, like any other tenant.

## Stage 28, operations

**The owner approved the four recommendations, DEC-280001 to DEC-280004, on 2026-12-25, as recommended.** They are in [the memos](stages/28/DECISION_MEMOS.md).
D-61 to D-66 below are how the code does it. An AI coding assistant (Claude Code) made them while building, and they are **drafted by AI, pending Vamsi's review**.

**D-61. A paid refund is corrected with two new entries.** *(Drafted by AI, pending Vamsi's review.)* The first entry stays as it was. A reversal cancels it and a corrected entry replaces it. Only the
difference is paid, under its own action key. Books and receipts are compared before anything is saved.

**D-62. Setting the amount and releasing the money are two people's work.** *(Drafted by AI, pending Vamsi's review.)* This holds for $15 too. At $2,000 or more of corrected refund, two people release it.

**D-63. Stage 24 learns about other approved payments from a shared table.** *(Drafted by AI, pending Vamsi's review.)* Its agent stops at a second receipt for a case. A correction is one. Hiding it in a
second provider would have hidden real double payments as well, so the exact payment is recorded first and only an exact match is accepted.

**D-64. The rule that picks a winner was saved before the first comparison.** *(Drafted by AI, pending Vamsi's review.)* For loyalty and invoices: reach 70% right, then fewest wrong, then
most right, and a tie goes to the simpler option. The forecast is chosen by fewest units wrong, and the stock rule by lowest cost. The simplest option won 1 of 4. The
data was not changed afterwards. The Git history cannot show either point, because rule, data and results were committed together.

**D-65. For stock we advise against the winner.** *(Drafted by AI, pending Vamsi's review.)* Margin first costs less on our measure and leaves one store without almost half of its goods. The measure does
not count shoppers who stay away.

**D-66. No stand-in for missing exports.** *(Drafted by AI, pending Vamsi's review.)* The plan allowed one. The real exports exist, so a missing file makes the path incomplete.

## The real model run

**D-150. Real models are asked beside the apps, never inside them.** *(Drafted by AI, pending Vamsi's review.)* The runner has its own folder, needs a key and has caps. The apps call no model, and their saved results give the same files every time. So the exports stay as they were, and a note on six first pages points to the later result.

**D-151. A second result can overturn the first (Stage 28, DEC-280002).** *(Drafted by AI, pending Vamsi's review.)* On 200 new cases the classifier with notes and records got 196 right, and the posting steps 186. It is to run beside the steps without acting, until a third set of cases has been scored. Both of its wrong answers asked for a credit that was not due, one of them only too early. The new cases come from the generator of its training cases, which favors it.

**D-152. A language model may read invoices, and nothing more (Stage 28, DEC-280004).** *(Drafted by AI, pending Vamsi's review.)* Claude Haiku 5.5 read 147 of 150 and our patterns 64. The checks stay in ordinary code, and a person releases every payment run.

## About this public copy

A script builds it from the private repository: this stage's files, one commit, and no history. This stage reads what earlier ones published, and its code uses some of
theirs. So the modules that are really imported are here too, unchanged except for one comment: Stage 23 (the payment ledger that the case comes from) and Stage 24 (the dispute agent that paid the first refund, and the simulated payment provider). Their pages, documents, reports and own tests are not. The saved results come
out the same to the byte. The real model run is here with its cases, its answers and its scoring. The code that called the models needs a key, and it stayed in the private repository. The cost: `code_revision` in the exports names a commit that a reader cannot look up.
