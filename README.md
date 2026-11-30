# MCPair

**A checking kernel for Geant4, FLUKA, and PHITS inputs written by language models.**

Cross-code comparisons depend on the physical choices behind each input: reaction models, transport settings, nuclear data, and the definition of the scored quantity. MCPair makes those choices explicit. The language model writes each program's native inputs; a checking kernel uses a shared specification and native execution evidence to produce a **paired setting record**.

The record connects what each program actually used, what the author declared, and how the two configurations relate. This gives a concrete basis for the next question: **which setting changes the result, and by how much?**

The project has grown from thin-target Geant4/FLUKA checks to the Kyoto thick-lead case and a shared exit-spectrum contract reused with PHITS. This repository contains the setting records, executable contract replays, and thin-target numerical reproduction.

[Kyoto examples](evidence/kyoto/README.md) · [Thin-target records](evidence/records/) · [Run the companion](#offline-reproduction)

## Supported programs

| Program | Recorded version | Current examples and checks |
| --- | --- | --- |
| **Geant4** | 11.4.3 | Native settings and scoring evidence for the thin-target and Kyoto pairs |
| **CERN FLUKA** | 4-5.2 | Thin-target setting records and iron-yield reproduction; Kyoto settings and exit-spectrum checks |
| **PHITS** | 3.370 | Kyoto setting observations and the shared exit-spectrum contract, paired with Geant4 |

Current pairings are **Geant4/FLUKA** for the thin-target and Kyoto cases, and **Geant4/PHITS** for the Kyoto extension. [PHITS results and task coverage](#carrying-the-contract-to-phits)

## From native inputs to physical records

MCPair separates input generation, evidence extraction, and contract checking. Program-specific readers establish effective settings; the kernel checks them against the task and records their cross-code relationship. The same structure accommodates an aligned setting, a documented program-specific difference, or an item whose effective value is still unknown.

```mermaid
flowchart LR
    subgraph Inputs["Task and generation"]
        direction TB
        Spec["Shared physical specification"]:::spec --> LLM["Language model"]:::llm
        LLM --> Decks["Native inputs and declarations"]:::llm
    end
    subgraph Evidence["Program evidence"]
        direction TB
        Run["Paired native runs<br/>initialization and short probes"]:::code
        Read["Program-specific readback"]:::code
        Run --> Read
    end
    subgraph Check["MCPair kernel"]
        direction TB
        Contract["Settings and scoring contracts"]:::kernel --> Record["Paired setting record"]:::record
    end
    subgraph Use["Use the record"]
        direction TB
        Revise["Revise inputs or declarations"]:::feedback
        Compare["Select references<br/>and interpret differences"]:::result
    end
    Decks --> Run
    Decks --> Contract
    Spec --> Contract
    Read --> Contract
    Record --> Revise
    Record --> Compare

    classDef spec fill:#F1F5F9,stroke:#64748B,color:#0F172A
    classDef llm fill:#F3E8FF,stroke:#7C3AED,color:#2E1065
    classDef code fill:#E0F2FE,stroke:#0284C7,color:#0C4A6E
    classDef kernel fill:#DBEAFE,stroke:#1D4ED8,color:#1E3A8A,stroke-width:2px
    classDef record fill:#EFF6FF,stroke:#2563EB,color:#1E3A8A,stroke-width:2px
    classDef feedback fill:#FFEDD5,stroke:#EA580C,color:#7C2D12
    classDef result fill:#DCFCE7,stroke:#16A34A,color:#14532D
```

The Kyoto record keeps four questions separate:

| Question | What the record provides |
| --- | --- |
| What did the program use? | Effective values, evidence grades, and source locations |
| Does the declaration describe that setting? | A declaration check against the observed value |
| Does the setting satisfy the task? | A requirement check against the shared specification |
| How do the two programs relate? | Alignment, registered differences, conflicts, or unresolved items |

This separation preserves useful information when a configuration needs revision. A setting can be observed clearly yet disagree with the task; two programs can share a scoring definition while retaining different reaction models or nuclear-data libraries. [Kyoto contract](evidence/kyoto/src/xcode_accept/artifact_kernel/kyoto/contract.py) · [Example observations](evidence/kyoto/observations/)

## From thin targets to Kyoto

The thin-target work established how a setting record can distinguish an incorrect input from an incorrect description of that input, and guide reference selection before production. Kyoto extends that approach to a thick target, where the neutron observable is defined at escape from the target and combines contributions from several surfaces.

### A shared exit-spectrum definition

The Kyoto case uses 107 MeV protons incident on a natural-lead cylinder, 24 mm in radius and 30 mm long. Its common observable is the outward neutron crossing yield from the front, curved side, and back surfaces. The contract fixes the parts of this definition that must agree across programs:

| Quantity | Shared definition |
| --- | --- |
| Counted event | Outward neutron crossing weight, summed over all three surfaces |
| Neutron energy | Kinetic energy at target exit; bins `[0.7, 2)` and `[2, 20)` MeV |
| Polar angle | Relative to the incident beam; full-azimuth rings within ±2.5° of 60°, 90°, and 120° |
| Denominator | All completed incident protons, including histories with zero contribution, times energy-bin width and ring solid angle |

The result is one six-bin observable in neutrons per incident proton, MeV, and sr, expressed through different native scoring systems. The contract checks the angle reference, surface coverage, crossing weights, and normalization together. Settings such as material temperature, nuclear-data temperature, production cuts, and transport cutoffs retain their own identities in the accompanying physical record. [Shared scoring contract](evidence/kyoto/src/xcode_accept/artifact_kernel/exit_spectrum.py) · [Physical inventory](evidence/kyoto/src/xcode_accept/artifact_kernel/kyoto/inventory.py)

### Carrying the contract to PHITS

The Geant4/PHITS extension reuses the same exit-spectrum contract as Geant4/FLUKA. Program-specific observations supply the evidence, while the common predicate checks the physical definition. This makes the extension visible in the record itself:

| Archived pair | Exit-spectrum contract | Original task requirements |
| --- | --- | --- |
| Geant4/FLUKA | Pass | Listed requirements pass |
| Geant4/PHITS, initial attempt | Native tally error retained | Conflict |
| Geant4/PHITS, two revisions | Pass | Per-history variance and full parameter echo remain missing |

The PHITS examples show how the kernel records a successful scoring component alongside unfinished task requirements. They also preserve the initial `Unknown axis name` error and both subsequent versions, making the progression inspectable. The four replays comprise one FLUKA case and three versions of the PHITS task, each paired with the same Geant4 example. [Inputs, observations, and expected verdicts](evidence/kyoto/README.md)

## Physical choices in the thin-target case

### Scoring the intended quantity

In an earlier iron development case, the physics-setting checks passed, but FLUKA's native output identified a differential cross section where the task required yield per incident proton. The adopted cross-section factor was **20.534 mb**. Reading the scorer's normalization exposed an input change that was needed before the two results could represent the same observable. [Input and native output](evidence/records/early-Fe-scoring.json#L85-L129) · [Scoring record](evidence/records/early-Fe-scoring.json#L274-L339)

### Choosing the comparison from settings

For 800 MeV protons on thin natural iron, the archived default Geant4/FLUKA free-neutron yield ratio was **1.022**. With clustering enabled in both codes, the ratio was **1.315** for the same 4π, 35.18064–107.29429 MeV observable. The two comparisons used different clustering choices: numerical proximity alone did not identify the appropriate reference. [Four setting combinations](evidence/experiments/lower-half-case/presentation-20261114/four-cells.csv#L1-L9)

Initialization records for two later input pairs showed clustering enabled on both sides. Their production plan therefore selected the both-on reference before transport, and both production ratios agreed with it within two combined Monte Carlo standard errors. This connects the setting record to a reproducible numerical decision. [Initialization record](evidence/records/Fe-M01-r2.json#L48-L70) · [Preselected reference](evidence/records/formal-transport-plan.json#L14-L25)

![Geant4/FLUKA free-neutron yield ratios for thin natural iron, comparing clustering configurations and two subsequent production runs](assets/iron-yield-ratios.svg)

*The shaded band spans two Monte Carlo standard errors (MCSE) around the reference ratio. The compatibility test combines the reference and production standard errors.* [Figure script](assets/plot_iron_ratios.py)

## Offline reproduction

### Kyoto records

Run from the repository root with Python 3.10 or newer. The Kyoto replay uses only the standard library.

```sh
python3 -IB evidence/kyoto/verify.py --check
python3 -IB evidence/kyoto/verify.py --example fluka --json
python3 -IB evidence/kyoto/verify.py --example phits-feedback --json
```

`--check` returns 0 when all four archived verdicts are reproduced. Individual cases return 0 for satisfied task requirements, 1 for unmet requirements, and 2 for a package verification error. Inspect `table`, `physical_inventory`, and `scoring.pair` in the JSON output for the setting record and common scoring check.

### Iron yields

Use Python 3.13 with NumPy 2.2.6. Once NumPy is installed, verification runs offline.

```sh
python3 -m venv results/venv
results/venv/bin/python -m pip install numpy==2.2.6
results/venv/bin/python -IB evidence/verify.py --out results/run-1
```

The generated `verification.json` reports production ratios of **1.3192** and **1.3141**, computed from 800 Geant4 batches and 40 FLUKA streams per pair. Use a fresh output directory for each run. [Verification report](verification.json) · [Archived yields](evidence/units/)

## Evidence and coverage

The public materials provide two complementary forms of reproduction:

| Material | Starting evidence | Reproduced output |
| --- | --- | --- |
| Thin-target iron | Archived production yields, plus native crossings and tally cells for one batch and stream | Yield ratios, Monte Carlo uncertainties, and figure data |
| Kyoto | Observation extracts from the retained native jobs, with input identities and source locators | Paired setting records and task/scoring verdicts using the native checker's contract code |

The Kyoto extracts come from short interface probes. Repeating their native binding and readback requires the separately held execution receipts, fixed collectors, and calibration assets. Effective-value evidence and unresolved physical items remain explicit in the records. [Kyoto evidence and scope](evidence/kyoto/README.md#evidence-and-scope) · [Thin-target native example](evidence/example/formal-g000-f00/)

The supported cases use the retained input formats and collectors. Thin-target records include a separate register of 19 additional physical settings; Kyoto maps the physical inventory to the evidence available in each program. These records provide the basis for targeted revisions and setting-sensitivity comparisons.

## Transport software

The archived versions are listed under [Supported programs](#supported-programs). References for the three transport codes:

- **Geant4:** S. Agostinelli et al., *Nucl. Instrum. Meth. A* **506**, 250–303 (2003); J. Allison et al., *IEEE Trans. Nucl. Sci.* **53**, 270–278 (2006); J. Allison et al., *Nucl. Instrum. Meth. A* **835**, 186–225 (2016). [Geant4 publications](https://geant4.web.cern.ch/about/publications.html)
- **CERN FLUKA:** C. Ahdida et al., *Frontiers in Physics* **9**, 788253 (2022); G. Battistoni et al., *Annals of Nuclear Energy* **82**, 10–18 (2015). [FLUKA references](https://fluka.cern/documentation/references)
- **PHITS:** T. Sato et al., *J. Nucl. Sci. Technol.* **61**, 127–135 (2024). [PHITS and references](https://phits.jaea.go.jp/)

## Licensing

MCPair code and the physics checklist use the MIT License. Original research data, records, documentation and figures use CC BY 4.0. The archived FLUKA output files and quoted third-party material retain their original notices and are excluded from both grants. [Licence scope and attribution](LICENSE)
