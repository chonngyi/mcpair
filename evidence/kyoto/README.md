# Kyoto setting and scoring checks

The Kyoto examples check 107 MeV protons incident on a natural-lead cylinder. The shared observable is the outward neutron crossing yield at the two ends and the curved wall, scored in six exit kinetic-energy and beam-axis angle bins. The denominator uses all completed incident protons, including histories with no contribution, multiplied by each bin's energy width and full-ring solid angle.

This companion runs the Kyoto setting and scoring contract on observations extracted from four retained native jobs paired with the same Geant4 example. It uses the native checker's contract code to produce paired records of task requirements, declarations, setting differences, and scoring definitions. The extracts preserve effective values, evidence grades, source locators, bin counts, and denominators.

## Run the examples

From the MCPair repository root, use Python 3.10 or newer. These commands were verified with Python 3.13 and need only the standard library.

```sh
python3 -IB evidence/kyoto/verify.py --check
python3 -IB evidence/kyoto/verify.py --example fluka --json
python3 -IB evidence/kyoto/verify.py --example phits-feedback --json
```

| Case | Listed task requirements | Shared exit-spectrum definition |
| --- | --- | --- |
| `fluka` | Pass | Pass |
| `phits-first` | Conflict | Conflict. PHITS reported `Unknown axis name` in `[T-Cross]`. |
| `phits-raw` | Conflict. Per-history variance and full parameter echo are missing. | Pass |
| `phits-feedback` | Conflict. The same two requirements remain unmet. | Pass |

The three PHITS cases retain the initial attempt and two revisions of the same task. All four paired records have a declaration verdict of `not_provided`, reflecting the absence of separately bound model declarations.

`--check` checks file hashes and all expected verdicts, including the retained failure. Its exit status is 0 when all match. A single example returns 0 when its listed record requirements pass, 1 when the expected record contains unmet requirements, and 2 when package verification fails. With `--json`, inspect `table`, `physical_inventory`, and `scoring.pair` within the example's record.

## Evidence and scope

[Cases](examples.json) · [Observation extracts](observations/) · [Input copies](inputs/) · [File hashes](MANIFEST.json) · [Contract](src/xcode_accept/artifact_kernel/kyoto/contract.py)

The Geant4 and FLUKA input copies retain their original bytes. In the PHITS copies, `<PHITS_INSTALL_DIR>` replaces the local installation directory. The `input_sha256` fields identify executed originals, and the companion manifest hashes the distributed copies. Source locators and archive hashes refer to the retained evidence from which the extracts were made. The original receipts, native outputs, fixed-host components, and calibration assets are held separately and are needed to repeat native binding and readback. The public replay starts from the supplied observations and checks their contract; output agreement alone cannot establish the setting record.

The archived probes used Geant4 11.4.3, CERN FLUKA 4-5.2, and PHITS 3.370 with fixed collectors. Their short histories supply interface observations; the reproducible outputs here are setting records and contract verdicts. The records distinguish confirmed settings from unknown model choices and nuclear-data suitability. Compatible native runs require the corresponding transport installation, nuclear data, and collector assets.
