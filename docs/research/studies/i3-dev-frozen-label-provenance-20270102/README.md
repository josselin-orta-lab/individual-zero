# Frozen DEV #35: provenance of the two label disagreements

The [label agreement readback](../i3-dev-frozen-label-agreement-20270102/README.md)
found two distinct personally dry and externally wet target labels in 547 joint
observations. This follow-up reads **only the two identified truth-arm originals**
(unit-235 and unit-259, source commit and hashes in the report); no native
engine, random draw, motor, or World replay is executed. The original filter
already explicitly separates sensor disagreement; no new scoring rule.

The downloaded original gzips and individual receipts are pinned to the
original inventory. Both compressed and raw byte counts and SHA-256 values
match; the manifest IDs and terminal heads match their receipts. Independently
rehash 96 private settlement rows and 96 external observer rows, four terminal
seals, and verify 96 capture/prestate/info/native-step/poststate links (including
trace info digests). Read the exact seven source files against hashes in both
original manifests, not a later engine revision.

| Truth arm | Issue → target | Predecision geometry | Recorded bits | Personal process |
|---|---|---|---|---|
| 235 | 3 → 4 | origin (1,0), pre-position (2,0), adjacent west | actual wet, stored dry | PAID, STAMP_STORED, DEBT_PROCESSED_MASKED |
| 259 | 21 → 22 | same geometry | actual wet, stored dry | PAID, STAMP_STORED, DEBT_PROCESSED_MASKED |

In both cases the observer and personal settlement bind to the same capture
digest and predecision state, same native step and exact info receipt. A mismatch
of selected tick or coordinate is not seen in those supplied chains. Personal
integrity is 95 at both decisions.

At the source revision
[`fec802a3a0149212ea5b9caa49e6a22f6b3c3586`](https://github.com/josselin-orta-lab/individual-zero/commit/fec802a3a0149212ea5b9caa49e6a22f6b3c3586),
[`Mind.perceive()`](https://github.com/josselin-orta-lab/individual-zero/blob/fec802a3a0149212ea5b9caa49e6a22f6b3c3586/src/i3/modules/mind.py#L698-L711)
may turn a wet neighboring cell into a dry perceived cell. The miss parameter
in [`capacities()`](https://github.com/josselin-orta-lab/individual-zero/blob/fec802a3a0149212ea5b9caa49e6a22f6b3c3586/src/i3/modules/body.py)
is 0.2 × (1 − integrity/100), here 1/100. The
[`World.capture()`](https://github.com/josselin-orta-lab/individual-zero/blob/fec802a3a0149212ea5b9caa49e6a22f6b3c3586/src/i3/modules/world.py)
cell bit uses actual stock before action. The detached
[truth observer](https://github.com/josselin-orta-lab/individual-zero/blob/fec802a3a0149212ea5b9caa49e6a22f6b3c3586/src/i3/runtime/personal_transition_truth_observer.py)
reads the actual predecision origin stock and binds its primitive to the
existing native/private settlement. The
[personal paid storage](https://github.com/josselin-orta-lab/individual-zero/blob/fec802a3a0149212ea5b9caa49e6a22f6b3c3586/src/i3/modules/personal_temporal_dev_mind.py#L28-L34)
uses the perceived origin bit after funded refresh.

**Interpretation:** these two discrepancies are consistent with the coded
adjacent sensor miss, not evidence that the stored experience should be
corrected with external truth. The audited payload does not include raw
random draws or the capture payload reconstructed independently; the causal
miss event is not proved by an independent replay. The 1/100 is a parameter
calculated from the source for these two occurrences, not an estimated miss
rate over all labels. No changes to the historical labels, candidate or
policy; no scientific verdict.

Reproduce the exact compact report using
`python tools/i3_frozen_label_provenance.py DIRECTORY` with the two
`unit-N.json.gz`, the respective `unit-N-RECEIPT.json`, and the seven
unchanged source files under `DIRECTORY/source/src/i3/`. Obtain them using
the exact origins in the report. The reader never executes or imports that
source; static tests cover link, terminal, and strict input pins. Static CI
does not repeat the raw download or native measurement.
