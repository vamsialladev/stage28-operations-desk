# Event dictionary

> Independent case study on a fictional company. All data is synthetic. People and approvals are simulated.

One list for four divisions. An event that is not here, belongs to another division or lacks a field is refused.

| Event | What happened | Who may use it | Must hold |
|---|---|---|---|
| `appeal_opened` | A customer disputes a refund that was already paid | Financial Services | `claim`, `claimed_minor`, `reason` |
| `appeal_upheld` | An independent reviewer keeps the first result | Financial Services | `reason` |
| `correction_ruled` | An independent reviewer sets the right amount | Financial Services | `corrected_minor`, `reason` |
| `payment_approved` | A person approves paying the exact difference | Financial Services | `payload_hash`, `role`, `difference_minor` |
| `payment_started` | The intent is on record before the provider is asked | Financial Services | `payload_hash`, `correction_key` |
| `correction_posted` | Reversal and corrected entry posted, first entry untouched | Financial Services | `receipt_id`, `entries`, `balance_minor` |
| `data_refreshed` | The records behind a case were read again | Financial Services, Hospitality, Enterprise Technology | `as_of`, `source_hash` |
| `credit_checked` | The posting steps were walked to the first broken one | Hospitality | `cause`, `action` |
| `replay_requested` | An analyst asks to post a missing credit | Hospitality | `points`, `days_since_stay` |
| `replay_approved` | A manager lets the credit be posted, once | Hospitality | `points` |
| `invoice_checked` | Invoice compared with order and receipt | Enterprise Technology | `result`, `flags` |
| `exception_decided` | A person rules on a flagged invoice | Enterprise Technology | `outcome`, `reason` |
| `stock_allocated` | Scarce stock shared between stores | Commerce & Operations | `method`, `units` |
