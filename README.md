# MCPair

**Cross-code verification of LLM-generated inputs for Geant4, FLUKA, and PHITS**

Two Monte Carlo particle transport codes can predict nearly identical neutron yields with different physics settings. In the [800 MeV proton benchmark on thin iron](#within-code-switch-responses-versus-output-proximity), the default Geant4/FLUKA free-neutron yield ratio was **1.022 ± 0.022** (4π, 35.18–107.29 MeV, ±2 MCSE). Geant4 had light-cluster formation enabled and CERN FLUKA had coalescence disabled.

MCPair checks physics settings and tallies before production runs. It treats large language models (LLMs) as untrusted input generators. A deterministic kernel reads the native inputs, initialization or probe output, and scoring code. The [paired setting record](#architecture-and-paired-records) shows what each code used, what the input author declared, and what the task required.

**Try it offline** from the repository root with Python 3.10+. The [Kyoto neutron exit spectrum example](#thick-target-contract-and-phits-reuse-107-mev-kyoto-pb) needs only the Python standard library.

```sh
python3 -IB evidence/kyoto/verify.py --check
```

An exit code of `0` means all four archived verdicts were reproduced, including the expected PHITS conflicts. With NumPy you can also [reproduce the thin-iron neutron yields and covariances](#offline-reproduction) from archived Geant4 and FLUKA results.

<details>
<summary>中文简介 · 蒙特卡罗粒子输运的跨程序输入核查</summary>

MCPair 在正式计算前核对大语言模型生成的 Geant4、FLUKA 和 PHITS 输入，检查物理设置和计分定义是否符合共同的计算要求。利用仓库中的公开记录，可以离线核查京都厚铅靶的出射中子能谱计分，也可以复算薄铁靶的中子产额与协方差。

</details>

[Supported codes](#supported-codes) · [Architecture](#architecture-and-paired-records) · [Codex CLI compatibility](#codex-cli-and-coding-agent-compatibility) · [Thin-target case](#thin-target-verification-and-yield-shifts-800-mev-fepb) · [Kyoto and PHITS](#thick-target-contract-and-phits-reuse-107-mev-kyoto-pb) · [Offline reproduction](#offline-reproduction)

---

## Supported codes

| Program | Version | Verified pairs and archived evidence |
| --- | --- | --- |
| **Geant4** | 11.4.3 | Thin-target Fe/Pb setting records, iron yield reproduction, and Kyoto paired baseline |
| **CERN FLUKA** | 4-5.2 | Thin-target Fe/Pb setting records, tally-repair trace, iron yield reproduction, and Kyoto pair |
| **PHITS** | 3.370 | Kyoto setting observations and shared exit-spectrum sub-contract, paired with Geant4 |

Current archived pairs cover **Geant4/FLUKA** on 800 MeV thin iron/lead and 107 MeV stopping lead, and **Geant4/PHITS** on the 107 MeV stopping-lead exit-spectrum sub-contract.

## Architecture and paired records

MCPair separates untrusted input generation, runtime evidence extraction, and deterministic contract checking before production histories are committed.

![MCPair pre-transport verification architecture](assets/architecture.svg)

*Pre-transport workflow from untrusted LLM inputs and lightweight native receipts through the four-judgment kernel to researcher decisions.* [Diagram script](assets/draw_architecture.py)

Each paired record evaluates four judgments independently:

| Judgment | What the record captures |
| --- | --- |
| **Effective setting** | Executed values, evidence grades, and native source locators |
| **Declaration accuracy** | Whether structured author declarations match runtime readback |
| **Task conformance** | Whether effective settings and tallies satisfy the shared specification |
| **Cross-code relation** | Aligned settings, registered program differences, conflicts, or unprinted items |

Keeping these four verdicts separate gives an unambiguous rule before running production histories: retain conforming native decks when only declarations err, repair cards and re-verify when the effective observable deviates, and record shared scoring sub-contracts without overclaiming whole-task completion. [Kyoto contract](evidence/kyoto/src/xcode_accept/artifact_kernel/kyoto/contract.py) · [Thin-target kernel](evidence/settings-source/base_kernel.py) · [Example observations](evidence/kyoto/observations/)

### Codex CLI and coding-agent compatibility

All LLM-authored input-generation and review experiments archived with MCPair were executed with **`gpt-6.1-sol` (`high` reasoning effort)** inside **Codex CLI**. Because MCPair runs strictly as standalone Python CLI commands operating on native input files, optional JSON declarations, and runtime receipts—returning structured JSON/Markdown verdicts with standard exit codes (`0` pass, `1` open task requirements, `2` integrity failure)—it is **directly compatible with Codex CLI workflows** without requiring any vendor-specific plugin or model modification, and transfers cleanly to other CLI-based coding agents (such as Claude Code or custom shell pipelines).

## Thin-target verification and yield shifts (800 MeV Fe/Pb)

### Tally repair versus declaration updates

Separating task conformance from declaration accuracy isolates two opposite remedies across archived 800 MeV thin-target pairs:

- **Silent cross-section tally defect (card repair required):** Applying the nine scoring checks to an archived iron development deck that had passed clean execution and all 13 initial physics checks revealed that FLUKA's `USRYIELD` was scoring a plain differential cross section (`adopted cross section: 20.534 mb` for hydrogen) instead of per-primary neutron yield. Rewriting the cards to yield mode (`ixa=3`, unit `+21`) restored the intended observable (`1.0 mb` nominal factor). [Native output](evidence/records/early-Fe-scoring.json#L85-L129) · [Scoring record](evidence/records/early-Fe-scoring.json#L274-L339)
- **Declaration-only updates (valid decks preserved):** Four thin iron and lead evaluation pairs (`Fe-M01`, `Fe-C01`, `Pb-M01`, `Pb-C01`) passed all shared physics and scoring checks in round 1 while misreporting Geant4 target proton cut (`P26`), neutron cutoff presence (`P23`), or exact library IDs (`P28`). Updating only the structured declarations cleared all 22 checks in round 2 with every native input file checksum-identical. [Fe-M01 r2 record](evidence/records/Fe-M01-r2.json#L48-L70) · [All thin-target records](evidence/records/)

### Within-code switch responses versus output proximity

On 800 MeV protons incident on thin natural iron (4π, 35.18–107.29 MeV), toggling each code's light-cluster formation switch from off to on lowers the window free-neutron yield by **24.89% ± 1.44 pp** in Geant4 (`INCL++` cascade clustering) and **22.30% ± 1.83 pp** in CERN FLUKA (`PEANUT` coalescence, ±2 MCSE). Default Geant4 (on) paired with default FLUKA (off) produces a near-unity ratio of **1.022 ± 0.022** despite opposite switch states; enabling FLUKA coalescence (**+0.293**, to **1.315 ± 0.029**) or adding light-ion-bound neutrons on the same default histories (**+0.320**, to **1.341 ± 0.029**) shifts the ratio by ~0.3. Setting both switches to the same operational state yields **1.315 ± 0.029** (both on) and **1.360 ± 0.029** (both off); because the two cluster options differ microscopically and the codes retain baseline differences (including total inelastic cross sections, de-excitation chains, and cutoffs), these cross-code ratios reflect full-configuration baselines rather than an isolated single-mechanism gap. [Full 2×2 matrix](evidence/experiments/lower-half-case/presentation-20261114/four-cells.csv#L1-L9) · [Reference yields](evidence/experiments/lower-half-case/presentation-20261114/yields.csv#L1-L5)

Because pre-transport readbacks confirmed both switches active for `Fe-M01` and `Fe-C01`, both pairs selected the both-on reference (**1.315**) prior to production transport. Production runs (8 million primaries per code) reproduced the cross-code ratio at **1.3192 ± 0.0254** (`Fe-M01`) and **1.3141 ± 0.0269** (`Fe-C01`), and matched the corresponding same-code reference window yields within **+0.98%** (`z = +0.98`) and **+1.30%** (`z = +1.30`) in Geant4 (shared fixed scoring code) and **+0.64%** (`z = +0.60`) and **+1.35%** (`z = +1.20`) in FLUKA (full LLM-authored input and `USRYIELD` cards). [Preselected protocol](evidence/records/formal-transport-plan.json#L14-L25)

![Geant4/FLUKA free-neutron yield ratios for thin natural iron, comparing clustering configurations and two verified production runs](assets/iron-yield-ratios.svg)

*Shaded band: ±2 MCSE around the preselected both-on reference (`1.315`). Production compatibility combines reference and production standard errors.* [Plot script](assets/plot_iron_ratios.py)

## Thick-target contract and PHITS reuse (107 MeV Kyoto Pb)

### Shared multi-surface exit-spectrum sub-contract

The thick-target extension models 107 MeV protons on a bare natural-lead cylinder (24 mm radius, 30 mm length) and binds native Geant4, FLUKA, and PHITS 3.370 tallies to one six-bin observable:

| Component | Shared contract definition |
| --- | --- |
| **Counted event** | Outward free-neutron crossing weight summed over front, curved side, and rear surfaces |
| **Exit energy** | Kinetic energy at target exit in `[0.7, 2)` and `[2, 20)` MeV |
| **Polar angle** | Full-azimuth ±2.5° rings at 60°, 90°, and 120° relative to the incident `+z` beam axis |
| **Normalization** | Divided by all completed incident protons (including zero contributors), ΔE, and ring ΔΩ |

The contract verifies surface coverage, polar reference axis, crossing weights, and normalization jointly, while code-specific settings (temperature, cutoffs, de-excitation models, nuclear-data libraries) retain explicit entries in the accompanying physical inventory. [Exit-spectrum contract](evidence/kyoto/src/xcode_accept/artifact_kernel/exit_spectrum.py) · [Physical inventory](evidence/kyoto/src/xcode_accept/artifact_kernel/kyoto/inventory.py)

### Contract reuse across Geant4/FLUKA and Geant4/PHITS 3.370

Applying the identical exit-spectrum sub-contract to Geant4/FLUKA and three archived versions of a Geant4/PHITS task separates scoring conformance from whole-task delivery:

| Archived pair | Exit-spectrum sub-contract | Requested task requirements | Key diagnostic |
| --- | --- | --- | --- |
| `fluka` (Geant4/FLUKA) | **Pass** | **Pass** (listed checks) | All listed geometry, source, and 6-bin scoring checks satisfied |
| `phits-first` (initial attempt) | **Conflict** | **Conflict** | Halted pre-transport on `Unknown axis name` in `[T-Cross]` |
| `phits-raw` (log-only revision) | **Pass** | **Conflict** | Scoring passes; per-history variance and full parameter echo missing |
| `phits-feedback` (feedback revision) | **Pass** | **Conflict** | Scoring passes; same two task requirements remain open |

The two runnable PHITS revisions are checked separately against the same Geant4 reference input, keeping the progression from pre-transport halt to verified scoring sub-contract inspectable. [Kyoto companion details](evidence/kyoto/README.md)

## Offline reproduction

### 1. Kyoto setting and scoring replays (Python 3.10+, standard library only)

```sh
python3 -IB evidence/kyoto/verify.py --check
python3 -IB evidence/kyoto/verify.py --example fluka --json
python3 -IB evidence/kyoto/verify.py --example phits-feedback --json
```

`--check` verifies file hashes and reproduces all four archived verdicts (exit code `0`). Single-case invocations return `0` when all listed task requirements pass, `1` when expected unmet requirements remain, and `2` on integrity failure. Inspect `table`, `physical_inventory`, and `scoring.pair` in the JSON output.

### 2. Thin-iron yield and covariance reproduction (Python 3.13, NumPy 2.2.6)

```sh
python3 -m venv results/venv
results/venv/bin/python -m pip install numpy==2.2.6
results/venv/bin/python -IB evidence/verify.py --out results/run-1
```

Reproduces `1.3192` (`Fe-M01`) and `1.3141` (`Fe-C01`) from 800 Geant4 batches and 40 FLUKA streams per pair, reconstructs `Fe-M01/g000-f00` directly from native files, and verifies all 71 manifest-bound files, 1,650 tabulated rows, and 58,320 covariance elements (always pass a fresh `--out` directory). [Reference verification report](verification.json)

## Repository layout and scope

| Path | Contents |
| --- | --- |
| [evidence/kyoto/](evidence/kyoto/) | Kyoto contract code, extracted observations, input copies, manifest, and `verify.py` |
| [evidence/records/](evidence/records/) | Thin-target paired records (`Fe`/`Pb` r1 & r2, `early-Fe-scoring.json`, transport plan) |
| [evidence/settings-source/](evidence/settings-source/) | Thin-target verification kernel, checklist, and scoring/reduction modules |
| [evidence/units/](evidence/units/) & [evidence/example/](evidence/example/) | Per-unit iron yields and native Geant4/FLUKA files for `Fe-M01/g000-f00` |
| [evidence/experiments/](evidence/experiments/) | Thin-iron switch-matrix datasets, analysis scripts, and [METHODS.md](evidence/experiments/recorded-input-transport/METHODS.md) |
| [assets/](assets/) | Architecture diagram, thin-iron yield-ratio figure, and generator scripts |

**Scope of this companion:** Thin-target verification checks 22 explicit runtime and scoring items alongside 19 separately registered internal settings, reproducing yields and covariances offline from archived units and one native batch/stream pair. Kyoto replays evaluate the native contract code directly on observation extracts from short interface probes; repeating native binding, readback, and transport requires the separately archived raw receipts, fixed host collectors, calibration assets, and local transport installations.

## Transport software

- **Geant4 11.4.3:** S. Agostinelli et al., *Nucl. Instrum. Meth. A* **506**, 250–303 (2003); J. Allison et al., *IEEE Trans. Nucl. Sci.* **53**, 270–278 (2006); J. Allison et al., *Nucl. Instrum. Meth. A* **835**, 186–225 (2016). [Geant4 publications](https://geant4.web.cern.ch/about/publications.html)
- **CERN FLUKA 4-5.2:** C. Ahdida et al., *Frontiers in Physics* **9**, 788253 (2022); G. Battistoni et al., *Annals of Nuclear Energy* **82**, 10–18 (2015). [FLUKA references](https://fluka.cern/documentation/references)
- **PHITS 3.370:** T. Sato et al., *J. Nucl. Sci. Technol.* **61**, 127–135 (2024). [PHITS references](https://phits.jaea.go.jp/)

## Licensing

MCPair code and physics checklists use the **MIT License**; original research data, records, documentation, and figures use **CC BY 4.0**. Archived FLUKA outputs and quoted third-party materials retain their original notices and are excluded from both licenses. [LICENSE](LICENSE)
