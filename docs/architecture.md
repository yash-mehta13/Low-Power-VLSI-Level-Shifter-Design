# Circuit Architectures

This page describes the six circuits in the project: three existing level-shifter topologies, and the stacked version of each that the project proposes. Every schematic is the original Cadence Virtuoso capture from the project report. The transistor-level breakdown below was read from those schematics. Instance names (`PM0`, `NM1`, …) match the labels on the screenshots.

All circuits share the same test bench, visible in each schematic:

| Source | Type | Value |
|---|---|---|
| `V0` → `VddH` | DC | 3.3 V |
| `V1` → `VddL` | DC | 1.2 V |
| `V2` → `Vin` | Pulse | v1 = 0 V, v2 = 1.2 V, tr = 500 ps |

---

## 1. Conventional Level Shifter (CLS): 10 transistors

```mermaid
flowchart LR
    VIN([Vin<br/>0 → 1.2 V]) --> INV1["Input inverter<br/>PM0 / NM0<br/>(VddL)"]
    INV1 -- "Vin_b" --> INV2["Second inverter<br/>PM3 / NM3<br/>(VddL)"]
    INV1 -- "Vin_b" --> N1["NM1 pull-down"]
    INV2 -- "Vin (buffered)" --> N2["NM2 pull-down"]
    subgraph LATCH ["Cross-coupled latch (VddH = 3.3 V)"]
        P1["PM1"] <--> P2["PM2"]
        N1
        N2
    end
    LATCH --> OUT["Output inverter<br/>PM4 / NM4<br/>(VddH)"]
    OUT --> VOUT([Vout<br/>0 → 3.3 V])
```

| Stage | Devices | Supply | Role |
|---|---|---|---|
| Input inverter | PM0, NM0 | VddL | Produces the complement `Vin_b` |
| Second inverter | PM3, NM3 | VddL | Re-inverts to give a true-polarity drive |
| Differential pull-down | NM1 (gate = `Vin_b`), NM2 (gate = buffered `Vin`) | — | Pulls one side of the latch low |
| Cross-coupled load | PM1, PM2 | VddH | Regenerates the pulled-down side to a full VddH level |
| Output inverter | PM4, NM4 | VddH | Buffers the latch node to `Vout` |

<p align="center"><img src="images/schematics/01_conventional.png" width="900" alt="Conventional level shifter schematic"></p>

### Modified CLS (MCLS) with stacking: 13 transistors (+3 NMOS)

Each NMOS in the three inverters becomes a two-transistor series stack:

| Original | Stacked replacement |
|---|---|
| NM0 (input inverter) | NM0 + **NM5** |
| NM3 (second inverter) | NM3 + **NM6** |
| NM4 (output inverter) | NM4 + **NM7** |

<p align="center"><img src="images/schematics/04_conventional_stacked.png" width="900" alt="Conventional level shifter with stacking"></p>

---

## 2. Single-Supply Level Shifter (SSLS): 6 transistors

The single-supply shifter needs only `VddH`, so the low-voltage domain never has to be routed to the shifter. The input inverter runs from a *virtual* supply node created inside the cell.

```mermaid
flowchart LR
    VDDH([VddH 3.3 V]) --> NM1["NM1<br/>diode-connected NMOS<br/>(VddH − Vtn)"]
    VDDH --> PM1["PM1<br/>feedback PMOS<br/>(gate = Vout)"]
    NM1 --> VV(("virtual<br/>supply"))
    PM1 --> VV
    VIN([Vin]) --> INV1["Input inverter<br/>PM0 / NM0"]
    VV --> INV1
    INV1 --> INV2["Output inverter<br/>PM2 / NM2<br/>(VddH)"]
    INV2 --> VOUT([Vout])
    VOUT -. feedback .-> PM1
```

| Stage | Devices | Role |
|---|---|---|
| Virtual supply | NM1 (diode-connected from VddH) | Supplies the input inverter at about VddH − Vtn |
| Feedback restore | PM1 (gate = `Vout`) | When `Vout` is low, pulls the virtual supply up to full VddH |
| Input inverter | PM0, NM0 | Inverts `Vin` from the virtual supply |
| Output inverter | PM2, NM2 | Drives `Vout` from VddH (non-inverting overall) |

<p align="center"><img src="images/schematics/02_single_supply.png" width="900" alt="Single supply level shifter schematic"></p>

### Modified SSLS (MSSLS) with stacking: 8 transistors (+2 NMOS)

| Original | Stacked replacement |
|---|---|
| NM0 (input inverter) | NM0 + **NM3** |
| NM2 (output inverter) | NM2 + **NM4** |

<p align="center"><img src="images/schematics/05_single_supply_stacked.png" width="900" alt="Single supply level shifter with stacking"></p>

---

## 3. Contention-Mitigated Level Shifter (CMLS): 12 transistors

In a plain cross-coupled shifter, the weak low-voltage NMOS has to overpower a PMOS that is still fully on. The CMLS puts an input-driven PMOS in series with each cross-coupled PMOS. The pull-up that fights the pull-down is then switched off during the transition, which cuts both contention current and delay.

```mermaid
flowchart LR
    VIN([Vin]) --> INV1["Input inverter<br/>PM0 / NM0<br/>(VddL)"]
    INV1 --> INV2["Second inverter<br/>PM3 / NM3<br/>(VddL)"]
    subgraph CORE ["Contention-mitigated core"]
        direction TB
        PU["Cross-coupled pull-ups<br/>PM2 / PM5 (m = 4)"]
        PS["Series input-controlled PMOS<br/>PM1 (m = 4) / PM6 (m = 2)"]
        PD["Pull-downs<br/>NM1 / NM2"]
        PU --> PS --> PD
    end
    INV1 --> CORE
    INV2 --> CORE
    CORE --> OUT["Output inverter<br/>PM4 / NM4<br/>(VddH)"]
    OUT --> VOUT([Vout])
```

| Stage | Devices | Role |
|---|---|---|
| Input inverters | PM0/NM0, PM3/NM3 | Generate complementary low-voltage drive |
| Cross-coupled pull-ups | PM2, PM5 | Latch the internal nodes |
| Series PMOS | PM1, PM6 | Cut the pull-up path of the side being pulled down |
| Pull-downs | NM1, NM2 | Pull one internal node low |
| Output inverter | PM4, NM4 | Buffers to `Vout` on VddH |

<p align="center"><img src="images/schematics/03_contention_mitigated.png" width="900" alt="Contention mitigated level shifter schematic"></p>

### Modified CMLS (MCMLS) with stacking: 15 transistors (+3 NMOS)

| Original | Stacked replacement |
|---|---|
| NM0 (input inverter) | NM0 + **NM7** |
| NM3 (second inverter) | NM3 + **NM6** |
| NM4 (output inverter) | NM4 + **NM5** |

<p align="center"><img src="images/schematics/06_contention_mitigated_stacked.png" width="900" alt="Contention mitigated level shifter with stacking"></p>

---

## Transistor count summary

| Topology | Existing | Stacked | Added devices |
|---|:-:|:-:|---|
| Conventional | 10 | 13 | 3 NMOS |
| Single supply | 6 | 8 | 2 NMOS |
| Contention mitigated | 12 | 15 | 3 NMOS |

> **Note on the CMLS supply label.** In the CMLS screenshots, the pin at the top of the PM2/PM5 pull-ups reads `VddL`, not `VddH`. If that is the actual connection, the internal nodes cannot swing to 3.3 V. That would match the partial 2.6 V – 3.3 V output swing in the waveforms. See [report-notes.md](report-notes.md).
