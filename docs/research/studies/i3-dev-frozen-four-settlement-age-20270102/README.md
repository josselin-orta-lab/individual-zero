# Frozen DEV #35: how recent are the four settled targets?

This post hoc engineering readback uses the pinned
[four-settlement coverage projection](../i3-dev-frozen-four-settlement-support-20270102/SUPPORT_READBACK.json).
It adds age and analyst-only structural phase distributions for the **last
four distinct selected personal settlements strictly before issue**. It does
not score their errors, declare them favorable or unfavorable, or modify
the original #35 comparator or stopped #37 protocol.

| family | supported occurrences | at least one of last four crosses an earlier structural phase | all four in current phase |
|---|---:|---:|---:|
| external-labelled | 230 | 210 | 20 |
| personally settled | 111 | 95 | 16 |
| personally settled, switch profiles | 49 | 43 | 6 |

The oldest of the four precedes the issue by 7–23 ticks (median 13) for
both label families overall. In the two primary switch-profile cells,
all 21 supported personal occurrences contain at least one previous-phase
settlement. In the two technical-repeat switch cells, 22 of 28 do.
All ten block/profile cells and both families are preserved separately in
[AGE_REPORT.json](AGE_REPORT.json), with distributions of number of current
phase settlements (0–4), oldest/newest settlement ages, and issue phase.
Pair counts for crossing and within-phase sets can overlap.

This distinction is important: four available personal settlements do not
establish four *temporally local* experiences. Structural phase is visible
to the analyst in these old experimental conditions, not to the individual's
native decision policy. A phase boundary is not evidence that the individual
observed a regime transition or that the stored errors became irrelevant.
No phase, environment label, age cutoff or threshold is fed into the engine
or used to reclassify prior results. A future protocol could report the
age of its actual paid history and use a separately pre-exposed test of
renewal; this readback neither selects that intervention nor predicts its
benefit or coverage.

Exact projection and per-cell support totals are verified against the
previous frozen report. No native run, reservation, new score, policy
change, price, activation or scientific verdict.
