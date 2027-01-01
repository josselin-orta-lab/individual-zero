# DEV #35: observed position and availability at the predicted deadline

This is a post hoc partition of the already frozen geometry audit, SHA-256
`be40e46984c67b4455e6279ec4dde87933f7bbefca49022d3129accadd7e1ebb`.
It is not a new experiment, prediction score, first-arrival analysis, model
selection, or causal estimate. The source audit uses pre-action position at
the **planned arrival tick** and at the nominal perceptual tick one earlier.
Being elsewhere at that tick does not establish that the agent never visited
the origin before or after it. Being at the origin is neither an ingestion
nor a distinct arrival event. These are forecast occurrences, not independent
lives or visits.

## Why arrival geometry matters

| Fixed existing query set | All | Primary |
|---|---:|---:|
| Defined forecast occurrences | 730 | 291 |
| Pairs with defined occurrences | 119/160 | 116/160 |
| Selected origin option | 364 | 142 |
| First action closer to origin | 558 | 216 |
| At origin at planned arrival tick | 317 | 127 |
| At origin among selected origin option | 201 | 85 |
| At origin among other selected options | 116 | 42 |
| Selected origin option, elsewhere or adjacent at planned tick | 163 | 57 |
| Paid availability at planned arrival tick | 338 | 134 |
| Of these, at origin | 317 | 127 |
| Of these, adjacent | 21 | 7 |
| Paid availability at nominal perceptual tick | 548 | 216 |
| Paid availability at both ticks | 326 | 132 |
| Nominal tick only paid | 222 | 84 |
| Planned arrival tick only paid | 12 | 2 |

One all-query target at the planned tick was beyond native termination. Zero
nominal target rows were at the physical origin. Paid availability does not
imply settlement: see the frozen work/terminal reconciliation and original
funnel. The table cannot identify the effect of selecting an option or justify
relabelling the original forecast against a different target. More reliable
information at a nominal tick does not by itself establish the adaptive value
of information that was available when the agent could use the resource.

The independent Python 3.11 and 3.12 re-partitions of the exact source
produced byte-identical `GEOMETRY_PARTITION.json` (SHA-256
`385189b7b0d7e58c76f0a0ce0169fe3e0087c25323d154ddb698469d61305d5a`).
It reports each block/profile separately. Run the existing
`i3_perceptual_gap_two_retained_paid_geometry_audit.py` read-only on the
verified #35 originals to reproduce the pinned source. Then run
`tools/i3_retained_paid_frozen_geometry_reconciliation.py <GEOMETRY.json> <fresh-output>`.
No scientific verdict, activation, policy change, new reservation, or new
exposure is implied.
