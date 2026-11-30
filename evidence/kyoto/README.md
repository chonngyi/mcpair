# Kyoto setting and scoring checks

MCPair checks a bounded setup for 107 MeV protons incident on a natural-lead cylinder. The shared observable is the outward neutron crossing yield at the two ends and the curved wall, scored in six exit kinetic-energy and beam-axis angle bins. The denominator uses all completed incident protons, including histories with no contribution, multiplied by each bin's energy width and full-ring solid angle.

This companion replays the Kyoto setting and scoring contract on observations extracted from four retained native jobs paired with the same Geant4 example. It uses the same contract code as the native checker. The extracts preserve effective values, evidence grades, relative source locators, and the short-probe bin counts and denominators. The replay checks the listed task requirements, declarations when supplied, registered differences, unresolved checklist items, and the scoring definition. Results are specific to the retained fixed-host setup.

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

For these four cases, separately bound model declarations were unavailable and the declaration verdict is `not_provided`. The raw-log and feedback revisions are two versions of the same PHITS task. PHITS support here covers the shared scoring sub-contract and selected native observations. The full task still requires variance by history and a complete parameter echo. Model selection and nuclear data suitability remain separate from the scoring replay.

`--check` checks file hashes and all expected verdicts, including the retained failure. Its exit status is 0 when all match. A single example returns 0 when its listed record requirements pass, 1 when the expected record contains unmet requirements, and 2 when package verification fails. With `--json`, inspect `table`, `physical_inventory`, and `scoring.pair` within the example's record.

## Evidence and scope

[Cases](examples.json) · [Observation extracts](observations/) · [Input copies](inputs/) · [File hashes](MANIFEST.json) · [Contract](src/xcode_accept/artifact_kernel/kyoto/contract.py)

The Geant4 and FLUKA input copies retain their original bytes. In the PHITS copies, `<PHITS_INSTALL_DIR>` replaces the local installation directory. The `input_sha256` fields identify executed originals, and the companion manifest hashes the distributed copies. Source locators and archive hashes refer to the retained evidence from which the extracts were made. The original receipts, native outputs, fixed-host components, and calibration assets are held separately and are needed to repeat native binding and readback. The public replay starts from the supplied observations and checks their contract; output agreement alone cannot establish the setting record.

The archived probes used Geant4 11.4.3, CERN FLUKA 4-5.2, and PHITS 3.370. Execution of compatible native runs additionally needs the corresponding transport installation, nuclear data, and fixed collectors. The short probes test the scoring interface. Production estimates, arbitrary decks, a complete review of internal model settings, and detector or measurement response are outside the scope of this companion.
