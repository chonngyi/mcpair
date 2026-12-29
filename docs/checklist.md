# MCPair case notes

Shiyang Zhang · MCPair · [Evidence revision cceceb2](https://github.com/chonngyi/mcpair/tree/cceceb2de210704d933d10015a83657559549d2e/evidence) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

Paths below are relative to the repository root.

## FLUKA 4-5.2 · early iron scoring

- In `evidence/records/early-Fe-scoring.json` compare S05 and S06 with the detector readback.
- Before repair, user normalization was 1 and the adopted cross section was 20.534 mb. After repair, the tally used yield mode with a nominal factor of 1 mb.
- In the separate Fe-M01 production example, `verification.json` reports the conversion and integral for the first bin under `cell_1_fe01_angle1`.

## Geant4 11.4.3 · Fe-M01

- In `evidence/records/Fe-M01-r1.json` and `Fe-M01-r2.json`, find P26.
- The answer changed from 0.1 to 0 mm. The effective proton production cut stayed at 0 mm.

## PHITS 3.370 · Kyoto

Run from the repository root with Python 3.10 or later.

```sh
python3 -IB evidence/kyoto/verify.py --check
python3 -IB evidence/kyoto/verify.py --example phits-feedback --json
```

The first command exits 0 if the four archived verdicts match. The second exits 1.
In `phits-feedback`, scoring passes while `requested_task.blockers` lists
`history_variance` and `full_parameter_echo`. The same two items remain open in `phits-raw`.

[Cases and sources](https://chonngyi.github.io/mcpair/checklist.html) · [Transport references](https://github.com/chonngyi/mcpair#transport-software) · [Licenses and exclusions](https://github.com/chonngyi/mcpair/blob/main/LICENSE)
