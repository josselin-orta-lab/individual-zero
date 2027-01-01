# DEV #35: reconciliation of recorded feedback work and pending debts

Post hoc arithmetic and identity checks on the already frozen internal #35
receipts, not a new experiment, estimator, gate, or native execution. The
originals remain under the historical retained-paid originals commit
`f98da5079c152eb513697ea767249f4d942f192c`. Both reports below were reproduced
byte-for-byte in Python 3.11 and 3.12 from the exact pinned sources. The
original source/cold audit remains authoritative; this report cannot replace
native authentication.

## Work that was recorded, not a no-feedback counterfactual

One arm per matched pair: 160 lives, 7,680 ticks. Feedback components recorded
122.7532 E and 290.45 V against recorded decision totals 2636.8436 E and
4160.386 V (4.6553% and 6.9813% respectively). The observer cost is already
part of decision work, not an additional bill. Removing the observer need not
save these amounts; decision structure/body trajectories may change. These
numbers are not a price for a proposed local-skill mechanism, nor any gain.

| Recorded component | E | V |
|---|---:|---:|
| Lookup | 1.4776 | 0 |
| Due debt processing | 60.3936 | 144.45 |
| Appraisal | 30.66 | 73 |
| Write | 30.222 | 73 |

The exact arithmetic is checked per phase, cell, pair-arm population and
both-arm total. Do not double one-arm counts or pool predictive outcomes.

## Distinct debt and capture denominators

730 registered = 547 settled + 179 missing at due + 0 expired + 4 terminal
pending. The 547 settlements occurred over 540 distinct paid capture ticks.
The four pending include one target beyond terminal, two with no processing
budget, and one with a stored stamp and paid appraisal but unfunded processing. A stored
observation is not necessarily a settled personal target score. Neither
unfunded/absent nor undefined targets are dry bits.

These distinctions are corroborated by the already-qualified plan, cold
receipt, work and funnel; no new model prediction or label has been derived.

## Reproduction

Use the original frozen plan and cold report, and the original ancillary
work/funnel outputs from the existing retained-paid audit readers. The exact
input SHA-256 values are checked by the scripts themselves. Output files must
be fresh. Run independently under both Python versions and compare bytes:

- `tools/i3_retained_paid_frozen_work_decomposition.py <ACTUAL_WORK.json> <output>`
- `tools/i3_retained_paid_frozen_terminal_reconciliation.py <PLAN.json> <COLD_REPORT.json> <ACTUAL_WORK.json> <FUNNEL.json> <output>`

`WORK_DECOMPOSITION.json`: SHA-256
`5e95074b6876fc156e6f01ccd04a1ac1d3eae050a1c928b41e5b0a61261b2254`.
`TERMINAL_FUNNEL.json`: SHA-256
`d4f17ba3be633e990e6366593b2c1b153305bff36972989123113641d63b78aa`.

No proposed skill work is priced, no absent target is imputed, no motor or
body is changed, no new reservation is made, and no scientific verdict issued.
