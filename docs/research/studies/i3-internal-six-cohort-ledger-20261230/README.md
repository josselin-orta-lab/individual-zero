# Six internal ordinary-native DEV cohorts — frozen read-only corpus ledger

This fixed snapshot independently re-reduces the six already consumed and Git-restored internal DEV studies from 30 December 2026. **No life is started, no experiment is retried and no scientific gate is combined.** Each study retains its own original disposition, including the insufficient complete decision-boundary coverage. I1 remains the active generation; I3 is reference research. M11 and external independence are not established.

| Fixed cohort | Sealed lives | Native motor ticks | Original files | Internal DEV disposition |
|---|---:|---:|---:|---|
| Phase settlement | 8 | 128 | 32 | Coverage pass |
| Funding boundary | 16 | 128 | 56 | Coverage pass |
| Decision boundary | 16 | 128 | 56 | Insufficient coverage |
| Funded prefix | 32 | 128 | 104 | Coverage pass |
| Learning transition | 24 | 384 | 80 | Coverage pass |
| Direct birth-site return | 32 | 1,024 | 104 | Coverage pass |
| **Corpus inventory only** | **128** | **1,920** | **432** | **No combined verdict** |

`REGISTRY.json` pins each exact original and consumed commit, source module byte hashes, plan, inventory, cold report, expected disposition and file/byte totals. `COHORT_LEDGER.json` records an actual engine-free verification of all 432 files (4,816,742 bytes), 256 distinct numeric seed/index coordinates and the six cold reports, each byte-identical to that study's original report. The predecessor two restored stores additionally contained a byte-identical local-only cold recheck; those two files are explicitly excluded from the 432 remote original count. None of the other local files is accepted by the verifier. These totals describe the engineering corpus, not evidence for a shared scientific outcome, independent samples, effect, or success rate. The reference source scope is pinned by file hash in this ledger; it does not assert external source custody.

## Local read-only reconstruction

Restore the exact `original_commit` path `docs/research/studies/i3-native-<study>-dev-20261230/originals/` for every registry row to separate new local directories. The `originals_ref` is informative and should be checked against the exact commit before copying. Use a canonical JSON mapping keyed by the six registry `study` labels, each value a distinct absolute path to the restored directory. The private root map is **not part of this publication**. For example, the mapping has keys `phase-settlement`, `funding-boundary`, `decision-boundary`, `funded-prefix`, `learning-transition`, `birth-site-return`; point each at its actual restored root. No live engine or execution credential is required.

From the repository root, with the exact cold module bytes in the registry:

```sh
python -B -m tools.i3_internal_dev_ledger \
  "$PWD" \
  "$PWD/docs/research/studies/i3-internal-six-cohort-ledger-20261230/REGISTRY.json" \
  /absolute/path/to/local-root-map.json \
  /absolute/path/to/new-ledger.json
```

Canonical map keys must be sorted, separators compact (`json.dumps(mapping, sort_keys=True, separators=(',', ':')) + '\n'`), with no duplicate keys. The output path must not exist. Recomputed output must match `COHORT_LEDGER.json` byte-for-byte (`sha256 a387b317a08899d02a1fc08d8f4ea0a5c514e934ecd1822aedd23aa0bb0ff728`). The checker fails closed on altered bytes, wrong source, missing/extra file, foreign inventory, alias or overlap. It relies on separately performed Git restorations; it does not itself fetch refs, add files to GitHub or attest the entire historical artifact inventory. To add a future cohort, create a new registry version and report rather than changing this fixed snapshot. Scientific verdict `NOT_ISSUED` throughout.
