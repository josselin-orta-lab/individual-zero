# Frozen DEV #35: four previously settled targets — coverage only

The source is the sealed cold report at commit
[`f98da5079c152eb513697ea767249f4d942f192c`](https://github.com/josselin-orta-lab/individual-zero/blob/f98da5079c152eb513697ea767249f4d942f192c/docs/research/studies/i3-native-personal-perceptual-gap-two-retained-paid-dev-20270101/originals/COLD_REPORT.json),
7,451,784 bytes, SHA-256 `074ded33f7a7320c6189475bd05a550edf7413803521237ea33745878c10545c`.
This is a post hoc engineering coverage calculation. Its purpose is to
quantify the availability of the four-distinct-personal-settlement witness
before any future local-skill comparison; it is **not** an execution of
the stopped #36/#37 protocols, a new performance score or a new gate.

For each of 160 historical pairs, keep the earliest registration per target;
count distinct personally settled selected targets strictly before the
current issue tick (never same-tick settlement). No probability, loss or
label value is scored. For readout, keep source >=13, target <=48, source
and target in the same fixed phase. This later all-gap window is not the
original #35 gap-two primary selection, which remains unchanged. External
label availability is joined by exact issue and target, independently of
personal settlement; the only unmatched row is beyond the native horizon.

* 730 registered debts = 547 settled + 179 missing at due + 4 terminal
  pending. Earliest-target selection removes 15 duplicate registrations,
  retaining 715 occurrences and 540 settled targets.
* In the later all-gap window: 370 selected / 116 pairs; 230 / 82 have four
  strictly earlier personally settled distinct targets.
* All 370 external labels in the window are available. Of the 223 personally
  settled window labels on 103 pairs, 111 on 50 pairs have the four prior
  targets. The other 112 are **not scores of failure**; they lack that
  minimum historical support.
* Under the existing numerical minimum of 8 supported labels and 4 pairs,
  10/10 external and 7/10 personal cells reach the support minimum on these
  historical receipts. The three personal deficits are primary stable-low
  (7 labels, 3 pairs), balanced-lag2-neutral (6, 3), and switch-high-low
  (7, 5). Four prior observations are necessary for the witness to decide,
  not proof that its recent loss is favorable. These are historical 16-pair
  cells, not the later planned 32-pair cells. No future coverage estimate,
  gain or statistical power follows from these counts.

[SUPPORT_READBACK.json](SUPPORT_READBACK.json) contains the compact
occurrence projection and exact counts. The projection preserves only pair,
block, profile, issue, target, source, disposition, disposition tick and
external availability (not probabilities or label values). The reader
extracts from the exact pinned cold source supplied locally and reproduces
the compact readback; static tests independently check the projection and
strict prior/duplicate semantics. The original source and historical
readers are not changed. No engine execution, reservation, price,
activation or scientific verdict.
