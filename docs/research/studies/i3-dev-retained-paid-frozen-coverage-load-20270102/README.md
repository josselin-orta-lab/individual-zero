# DEV #35: feedback expenditure and planned-tick coverage margins

Post hoc arithmetic on the two frozen, source-locked reports
[work reconciliation](../i3-dev-retained-paid-frozen-work-reconciliation-20270101/WORK_DECOMPOSITION.json)
and [geometry partition](../i3-dev-retained-paid-frozen-geometry-reconciliation-20270101/GEOMETRY_PARTITION.json).
No occurrence-level join is established. The report uses the **all-queries**
margins in each exact block/profile cell, not the separate selected primary
subset. Equal registered/forecast counts in the ten cells do not authenticate
the same individual occurrence. No prior score, predictor, gate or policy changes.

In the frozen report, 730 registered debts correspond in aggregate to 730
defined queries, 547 settled debts, 548 nominal paid observations and 338 paid
observations at the planned tick. These counts are not interchangeable. Total
recorded feedback components, 122.7532 E and 290.45 V, are normalized by
registration count or planned-tick paid count as **aggregate descriptive ratios**.
They are not marginal prices, costs of individual paid labels, or causal
savings. The numerator includes feedback work regardless of whether a target
was eventually observed; no missed event is assigned a zero bill.

| all-query block | registered | planned-tick paid | coverage | E / registered count | E / planned-tick paid count |
|---|---:|---:|---:|---:|---:|
| primary | 323 | 160 | 49.54% | 0.1689 | 0.3411 |
| technical-repeat | 407 | 178 | 43.73% | 0.1675 | 0.3831 |
| overall | 730 | 338 | 46.30% | 0.1682 | 0.3632 |

The high and low stable technical-repeat cells have close expenditure per
registered count (0.16627 vs 0.16952 E) but very different planned-tick paid
coverage (34/99 vs 37/59). Their aggregate E / planned-tick paid counts are
0.48414 and 0.27032, about 1.79-fold apart. This motivates prospectively
reporting **coverage and actual paid work separately** in every ecological cell.
It does not demonstrate a causal cost of the environment, a new effective
skill, improved decisions, or a proposed price. Both currencies and all ten
cells are conserved as exact fractions in [COVERAGE_LOAD.json](COVERAGE_LOAD.json).

The source-locked reader and static tests reproduce the report without an
engine, native launch or reservation. No scientific verdict or activation.
