# MCPair

MCPair checks physics settings and scoring definitions in Monte Carlo inputs written by language models. The language model writes each code's native inputs; a checking kernel reads execution evidence against a shared specification. Its **paired setting record** identifies aligned settings, registered differences, and unresolved items before numerical results are compared.

This repository provides thin-target Geant4/FLUKA setting records and iron-yield reproduction, plus Kyoto setting and exit-spectrum replays for Geant4/FLUKA and Geant4/PHITS. [Thin-target record](evidence/records/Fe-M01-r2.json) · [Physics checklist](evidence/settings-source/checklist.json) · [Kyoto contract replay and examples](evidence/kyoto/README.md)

The workflow below shows the thin-target Geant4/FLUKA example. In its records, `effective` gives the setting the checker found, `confirmed` indicates whether the declaration agrees, and row-level `aligned` is `null` for code-specific settings. The 19 additional physical corners appear in a separate register. [Paired records](evidence/records/) · [Thin-target checker source](evidence/settings-source/)

```mermaid
flowchart LR
    subgraph Inputs["Input and author"]
        direction TB
        Spec["Shared problem specification"]:::spec --> LLM["Language model: inputs and declarations"]:::llm
    end
    subgraph Codes["Initialization"]
        direction TB
        G4["Geant4 init and fixed scorer"]:::code
        FL["FLUKA init and USRYIELD"]:::code
    end
    subgraph Verify["Verification"]
        direction TB
        Check["MCPair"]:::kernel --> Rec["Paired setting record: configurable settings and scoring"]:::record
    end
    subgraph Decision["Outcome"]
        direction TB
        Ref["Pre-transport use, e.g. select reference"]:::pass
        FB["Feedback: revise declarations or input cards"]:::feedback
    end

    LLM --> G4
    LLM --> FL
    Spec --> Check
    LLM -->|declarations| Check
    G4 -->|init and reducer| Check
    FL -->|init and USRYIELD| Check
    Rec -->|passed| Ref
    Rec -.->|mismatch| FB
    FB -.-> LLM

    classDef spec fill:#F1F5F9,stroke:#64748B,color:#0F172A,stroke-width:1.5px
    classDef llm fill:#F3E8FF,stroke:#7C3AED,color:#2E1065,stroke-width:1.5px
    classDef code fill:#E0F2FE,stroke:#0284C7,color:#0C4A6E,stroke-width:1.5px
    classDef kernel fill:#DBEAFE,stroke:#1D4ED8,color:#1E3A8A,stroke-width:2px
    classDef record fill:#EFF6FF,stroke:#2563EB,color:#1E3A8A,stroke-width:2px
    classDef feedback fill:#FFEDD5,stroke:#EA580C,color:#7C2D12,stroke-width:1.5px
    classDef pass fill:#DCFCE7,stroke:#16A34A,color:#14532D,stroke-width:1.5px
    style Inputs fill:#F8FAFC,stroke:#CBD5E1,color:#475569
    style Codes fill:#F8FAFC,stroke:#CBD5E1,color:#475569
    style Verify fill:#F8FAFC,stroke:#93C5FD,color:#1E3A8A
    style Decision fill:#F8FAFC,stroke:#CBD5E1,color:#475569

    linkStyle 8 stroke:#16A34A,stroke-width:2px
    linkStyle 9,10 stroke:#EA580C,stroke-width:2px
```

## Examples

**Fe-M02: cross section instead of yield.** In a retrospective scoring replay of an earlier development case, all 13 physics checks had passed and both scorers shared the same target surface and neutron energy–angle grid. From FLUKA's initialization output, MCPair flagged a mismatch between the required per-primary yield and the actual `USRYIELD` scorer. [Physics checks](evidence/records/M02-r5-table.md) · [Cards and FLUKA output](evidence/records/early-Fe-scoring.json#L85-L129) · [Scoring record](evidence/records/early-Fe-scoring.json#L274-L339)

| Code | Problem requirement / archived declaration | Verified scorer basis |
| --- | --- | --- |
| Geant4 | Per-primary yield required. No separate declaration in the archived record. | Fixed host computes a per-primary yield |
| FLUKA | Model described a per-primary yield | Initialization output gives `d²σ/(dE dΩ)` with an adopted cross-section factor of **20.534 mb** |

**Iron runs: choosing a reference before transport.** Earlier 800 MeV proton runs on thin natural iron scored outward free-neutron crossings per incident proton over 4π in the 35.18064–107.29429 MeV kinetic energy window. Initialization records for Fe-M01 and Fe-C01 showed clustering enabled in both codes, so the production plan fixed the both-on reference before transport; both subsequent ratios agreed with it within two combined Monte Carlo standard errors. [Four clustering combinations](evidence/experiments/lower-half-case/presentation-20261114/four-cells.csv#L1-L9) · [Fe-M01 record](evidence/records/Fe-M01-r2.json#L48-L70) · [Fe-C01 record](evidence/records/Fe-C01-r2.json#L48-L70) · [Preselected reference](evidence/records/formal-transport-plan.json#L14-L25)

![Geant4/FLUKA free-neutron yield ratios for thin natural iron showing four earlier clustering combinations and both formal runs matching the both-on reference](assets/iron-yield-ratios.svg)

*The shaded band extends two Monte Carlo standard errors (MCSE) on either side of the reference ratio. The pre-registered compatibility test combines the standard errors of the reference and production ratios.* [Figure script](assets/plot_iron_ratios.py)

**Kyoto lead cylinder: settings and a shared exit spectrum.** The Geant4/FLUKA pair passes the listed checks for the fixed 107 MeV proton setup and the six-bin outward neutron spectrum. Two PHITS revisions satisfy the common scoring definition, with per-history variance and full parameter echo still missing. The first PHITS attempt retains its native tally error. [Scope, examples, and runnable checks](evidence/kyoto/README.md)

## Offline reproduction

### Kyoto setting and scoring records

Use Python 3.10 or newer and the standard library to replay the four Kyoto records or inspect an individual case.

```sh
python3 -IB evidence/kyoto/verify.py --check
python3 -IB evidence/kyoto/verify.py --example fluka --json
python3 -IB evidence/kyoto/verify.py --example phits-feedback --json
```

`--check` returns 0 when all four archived verdicts are reproduced. Individual cases return 0 for satisfied task requirements, 1 for unmet requirements, and 2 for a package verification error. The FLUKA example returns 0; the PHITS examples return 1.

The Kyoto replay starts from archived observation extracts. Repeating native readback requires the separately held execution receipts, fixed-host assets, and calibration evidence. [Kyoto evidence and dependencies](evidence/kyoto/README.md#evidence-and-scope)

### Thin-target iron

Run from the repository root on macOS or Linux with Python 3.13. After NumPy is installed, `evidence/verify.py` runs offline.

```sh
python3 -m venv results/venv
results/venv/bin/python -m pip install numpy==2.2.6
results/venv/bin/python -IB evidence/verify.py --out results/run-1
```

In `results/run-1/verification.json`, `formal_transport` gives `ratio` values of **1.3192** for Fe-M01 and **1.3141** for Fe-C01. Each ratio divides the mean yield of 800 Geant4 batches by the mean yield of 40 FLUKA streams. For one Fe-M01 Geant4 batch and one independent FLUKA stream, the script also reconstructs yields from individual crossings and native `USRYIELD` cells. All other production yields are supplied per batch or stream. Use a fresh output directory for each run. [Thin-target verification report](verification.json) · [Native outputs](evidence/example/formal-g000-f00/) · [Archived yields](evidence/units/)

The simulations used Geant4 11.4.3 and CERN FLUKA 4-5.2. For Geant4 see S. Agostinelli et al., *Nucl. Instrum. Meth. A* **506**, 250–303 (2003), J. Allison et al., *IEEE Trans. Nucl. Sci.* **53**, 270–278 (2006), and J. Allison et al., *Nucl. Instrum. Meth. A* **835**, 186–225 (2016). For FLUKA see C. Ahdida et al., *Frontiers in Physics* **9**, 788253 (2022), and G. Battistoni et al., *Annals of Nuclear Energy* **82**, 10–18 (2015). [Geant4 publications](https://geant4.web.cern.ch/about/publications.html) · [CERN FLUKA](https://fluka.cern/) · [FLUKA references](https://fluka.cern/documentation/references)

## Licensing

MCPair code and the physics checklist use the MIT License. Original research data, records, documentation and figures use CC BY 4.0. The archived FLUKA output files and quoted third-party material retain their original notices and are excluded from both grants. [Licence scope and attribution](LICENSE)
