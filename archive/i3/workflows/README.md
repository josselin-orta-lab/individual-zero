# I3 historical workflow snapshot, 16 November 2026

The [original I3 proposal workflow](i3-proposal-checks-original-2026-11-16.yml) is retained **byte for byte** as Git blob `370f34867330bce828d5de03135bb4f801917641`. Its former path was `.github/workflows/i3-proposal-checks.yml` (2,324 lines; 111,686 bytes).

This copy lives under `archive/i3/workflows/`, **outside** GitHub's live `.github/workflows/` directory. It is historical executable source, not an approved repeat of any research allocation.

The following six historical jobs were already disabled with the literal gate `if: false`, and are now present **only in this snapshot**:

- `b1-original-custody`
- `stage2-three-arm-exploratory-once`
- `stage2-content-48-exploratory-once`
- `stage2-water-divergence-24-once`
- `stage2-realstate-fork-24-exploratory-once`
- `stage2-next-decision-24-exploratory-once`

At the 16 November retirement, the [live workflow](../../../.github/workflows/i3-proposal-checks.yml) retained its original PR/push filters, permissions, cancellation behavior and **all 22 other jobs byte-identically**. The source-pinned [static test](../../../tests/i3/test_workflow_archive.py) rejects archive tampering, changed historical triggers, unlisted modifications of surviving jobs and restored one-shot jobs.

**30 December 2026 — repeatable software CI only.** [Run 52854451504](https://github.com/josselin-orta-lab/individual-zero/actions/runs/52854451504), attempt 1, passed Python 3.11 but Python 3.12 reached the ten-minute job limit before the complete test suite finished. The sole admitted live-job delta is the `software` job's `timeout-minutes: 10` to `20`. Its complete tests, matrix, inputs, execution condition and permissions are unchanged. The static guard derives the expected software job from the frozen original by that exact single substitution, and continues to compare the other 21 jobs and the event header byte-identically. The archived YAML blob is unchanged; no native study, historical trigger or scientific allocation is authorized by this maintenance.

No job in this archive may be copied back to a live workflow to get another scientific life. An entirely new study would need its own preregistration, exact source/seed allocation, authority, technical gates, original evidence and non-retry contract.

[Workflow review](../../../docs/engineering/I3_WORKFLOW_RATIONALIZATION_2026-11-16.md) · [Current I3 status](../../../src/i3/docs/STATUS.md) · [Stage7 fixed protocol](../../../src/i3/docs/studies/stage7-persistence/STAGE7_PERSISTENCE_PROTOCOL_2026-11-16.md). A successful software workflow does not change the published Stage6 or Stage7 scientific verdict.

## Stage8-C technical one-shot archivé après consommation (18 novembre 2026)

Le workflow [Stage8-C complet](i3-stage8c-three-arm-technical-once-20261118.yml) a été déplacé de `.github/workflows/i3-stage8c-three-arm-technical-once-20261118.yml` vers ce dossier **après la réussite unique** de [GitHub Actions #44274085427](https://github.com/josselin-orta-lab/individual-zero/actions/runs/44274085427), tentative 1, source `4eae71e6c7c93c011d2660221f742e89223a18e8`. L'archive conserve **exactement le blob Git `ef56b69663ad984ee7b719a973ac111b46591f32`**, sans changement des octets. Python 3.11 et 3.12 ont réussi chacun 32 256 vies techniques avec plans préexposition, 4 608 mutations et 18 phases, et le reçu global a clos 64 512 vies **sans vie scientifique**. Ce workflow ne doit plus apparaître dans les jobs actifs ni être relancé sous une autre racine. La nouvelle étude Stage8-C scientifique ne pourra utiliser cette source ancienne pour se prétendre une cohorte admise.


## Stage8-F1M / F1N / F1O: transports closed, historical source only

The following 14 workflow definitions were moved out of the live Actions
directory from source snapshot `c9cdcb4137e13e0a38d16e2fbdc6c710cb2362e5`.
The original path was `.github/workflows/<filename>`. Every archived Git
blob is unchanged. The relocation does not change approvals, experiment
results, release evidence, or surviving workflows.

- [i3-stage8f1m-dev-causal-pilot.yml](i3-stage8f1m-dev-causal-pilot.yml): `a7e9fff6da8b501064b4e51cf876925bafcb4cfd`
- [i3-stage8f1m-heldout-science-manual-once.yml](i3-stage8f1m-heldout-science-manual-once.yml): `5830756a33be8a74640a1db8455064aae8dc02ad`
- [i3-stage8f1m-ph1-readonly-archive-audit.yml](i3-stage8f1m-ph1-readonly-archive-audit.yml): `d519455513f062a2b40e2dfd319eaaea2c20951c`
- [i3-stage8f1m-prereg-no-exposure.yml](i3-stage8f1m-prereg-no-exposure.yml): `2f44278c65e4dd9b0be9e76e2aac36286d8aa71a`
- [i3-stage8f1m-transport-dev-contract.yml](i3-stage8f1m-transport-dev-contract.yml): `043a6b402a925b31d1f8890e6e346e2ace90f51c`
- [i3-stage8f1m-transport-software-only.yml](i3-stage8f1m-transport-software-only.yml): `2bea1621627f1faf61046000e28035b116f5cba0`
- [i3-stage8f1n-dev-native-two-repetitions.yml](i3-stage8f1n-dev-native-two-repetitions.yml): `6e83c73b555b324812c2dfd3574e63b6f053d4c9`
- [i3-stage8f1n-heldout-science-manual-once.yml](i3-stage8f1n-heldout-science-manual-once.yml): `17b630a20debb1a38a47e2f2e2fada48dca35522`
- [i3-stage8f1n-one-shot-software-gate.yml](i3-stage8f1n-one-shot-software-gate.yml): `15843b2bf28e0d7413841b1b145c1765cede0a68`
- [i3-stage8f1n-ph1-archive-only.yml](i3-stage8f1n-ph1-archive-only.yml): `e9c40c68fd2514e0bc9f300971159bb4e7820816`
- [i3-stage8f1n-prereg-static-no-exposure.yml](i3-stage8f1n-prereg-static-no-exposure.yml): `4b2fa9c120261adbdab68f54c73297859e848ef1`
- [i3-stage8f1o-dev-native-cold.yml](i3-stage8f1o-dev-native-cold.yml): `eda8bbde7eee81d208b487bce6e46f749be6b949`
- [i3-stage8f1o-heldout-science-manual-once.yml](i3-stage8f1o-heldout-science-manual-once.yml): `f654ee0c42c703d7287eea6cd1ff2901cff9829b`
- [i3-stage8f1o-prereg-static-no-exposure.yml](i3-stage8f1o-prereg-static-no-exposure.yml): `5a96c078cce970cd0abcb5e6a74577f6264fe91f`

The F1M and F1N scientific verdicts are closed and negative; F1O completed
its one permitted exposure and did not meet its prospective thresholds.
These workflows, including DEV and archival checks, are retained as records,
not as current entry points. Do not copy them back to Actions, rerun a
historic cohort, or reallocate an exposed root. Repeatable software CI uses
`i3-proposal-checks.yml`. Three transport test files that expect the live workflow paths were also
relocated byte for byte. Run these transport assertions in the exact historic
checkout with their original paths, not from the archive directory:

- [test_stage8f1m_one_shot_transport.py](../tests/test_stage8f1m_one_shot_transport.py): `247a0f08e98e68e32bfbc7ec05e0c931cb729349`
- [test_stage8f1n_one_shot_transport.py](../tests/test_stage8f1n_one_shot_transport.py): `0cb0dab406e1b1a52c718eb96e0abbd477b5ad8d`
- [test_stage8f1o_one_shot.py](../tests/test_stage8f1o_one_shot.py): `f48cbc1ec980b1aabe4a3f7cfae54d975b779656`

Other tests and source pin definitions remain in place.

[F1M verdict](../../../docs/research/studies/stage8f1-paid-microdecision/STAGE8F1M_SCIENTIFIC_COLD_VERDICT_AND_ARCHIVAL_MEDIATION_2026-11-24.md) ·
[F1N verdict](../../../docs/research/studies/stage8f1-paid-microdecision/STAGE8F1N_SCIENTIFIC_COLD_VERDICT_AND_NATIVE_CUSTODY_2026-11-27.md) ·
[F1O cold archival release](https://github.com/josselin-orta-lab/individual-zero/releases/tag/i3-stage8f1o-t24-cold-heldout-once).
