# Frozen DEV #35: personal versus external label agreement

This is a post hoc comparison of **recorded labels**, not a performance
score or a new candidate admission criterion. Source: the exact pinned
[DEV #35 cold report](https://github.com/josselin-orta-lab/individual-zero/blob/f98da5079c152eb513697ea767249f4d942f192c/docs/research/studies/i3-native-personal-perceptual-gap-two-retained-paid-dev-20270101/originals/COLD_REPORT.json).
Its SHA-256 is `074ded33f7a7320c6189475bd05a550edf7413803521237ea33745878c10545c`.
The original report is untouched.

Pair identity, issue and perceptual target identify a row, not a common
authenticated label. The personal bit comes from the paid settlement;
the external bit comes from the actual recorded observer at the target.
Scheduled external truth is a third field, not substituted for the actual
observer. Compare only when both bits exist; retain unavailable labels
separately. The time window and strict four-prior-support convention are
those of the existing [coverage readback](../i3-dev-frozen-four-settlement-support-20270102/README.md),
not the original #35 score filter.

| Selection | Rows | Joint labels | Agree | Disagree | External only | Neither |
|---|---:|---:|---:|---:|---:|---:|
| All registered | 730 | 547 | 545 | 2 | 182 | 1 |
| Earliest target | 715 | 540 | 538 | 2 | 174 | 1 |
| Later all-gap window | 370 | 223 | 222 | 1 | 147 | 0 |
| Window with four prior personal settlements | 230 | 111 | 111 | 0 | 119 | 0 |

All 729 registered rows with both scheduled and actual external labels
agree on those two external fields. There are no personal-only labels.
There are two personally dry / external wet disagreements, both in the
technical-repeat block: compact3x2 intermittent switch-high-low/r1,
issue 3 target 4; compact4x2 persistent stable-high/r1, issue 21 target 22.
The second is in the later window, neither has four prior settlements.
The receipt and truth heads are retained in the report. The differing
bits are not corrected or averaged; the source does not establish which
semantics or event order caused the difference.

Thus, even where joint-label agreement is high, an external observation
is not a replacement for a personally paid observation. The zero
disagreements in the 111 jointly supported labels describe this selected
historical subset, not future equivalence or independent truth. Neither
label family may fill the 119 missing personal outcomes in that subset.

The reader verifies the exact source SHA-256 before extraction and
reuses unchanged strict coverage identity checks. The report preserves
all ten cell counts and both discordant source identities. Static tests
cover denominator arithmetic and missingness without a native run.
No new outcome score, forecast modification, motor execution,
reservation, scientific verdict, independent observer proof or activation.
