<h1 align="center">Low-Power VLSI Level Shifter Design</h1>

<p align="center">
  <b>Leakage-aware CMOS level shifters using the transistor-stacking technique</b><br>
  Conventional · Single-Supply · Contention-Mitigated: designed and simulated in Cadence Virtuoso / Spectre
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Cadence-Virtuoso%20%7C%20Spectre-c4001a" alt="Cadence">
  <img src="https://img.shields.io/badge/VddL%20%E2%86%92%20VddH-1.2%20V%20%E2%86%92%203.3%20V-0f766e" alt="Voltage">
  <img src="https://img.shields.io/badge/topologies-3%20existing%20%2B%203%20proposed-374151" alt="Topologies">
  <img src="https://img.shields.io/badge/license-MIT-blue" alt="License">
</p>

---

## Overview

Modern SoCs place logic, memory, analog and I/O blocks in different **voltage domains**. Every signal crossing from a low-voltage core (`VddL`) to a high-voltage domain (`VddH`) needs a **level shifter**. Level shifters sit idle most of the time, so their **subthreshold leakage** is a large share of their total power.

This project applies the **transistor-stacking technique** to three well-known level-shifter topologies. In each one, the NMOS pull-downs of the inverter stages are split into two series transistors. This creates a self-reverse-biased intermediate node that cuts OFF-state leakage. The original logic function does not change.

| | Existing | Proposed (stacked) |
|---|---|---|
| 1 | Conventional Level Shifter (CLS) | **Modified CLS (MCLS)**: +3 NMOS |
| 2 | Single-Supply Level Shifter (SSLS) | **Modified SSLS (MSSLS)**: +2 NMOS |
| 3 | Contention-Mitigated Level Shifter (CMLS) | **Modified CMLS (MCMLS)**: +3 NMOS |

## Key results

| Topology | Existing power | Stacked power | Power saving | Delay (existing → stacked) |
|---|--:|--:|:-:|:-:|
| Conventional | 498.33 pW | **402.23 pW** | **−19.3 %** | 2.274 → 2.338 ns (+2.8 %) |
| Single supply | 31.06 nW | **108.64 pW** | **−99.65 %** (286×) | 0.335 → 2.564 ns (+666 %) |
| Contention mitigated | 493.74 pW | **396.75 pW** | **−19.6 %** | 0.392 → 0.552 ns (+40.9 %) |

<p align="center">
  <img src="docs/images/charts/power_comparison.png" width="49%" alt="Power comparison chart">
  <img src="docs/images/charts/delay_comparison.png" width="49%" alt="Delay comparison chart">
</p>

**Takeaways.** Stacking lowers power in all three topologies. The single-supply shifter gains most, at the cost of a slower edge. The stacked CMLS is the best speed/power balance (≈ 397 pW at 0.55 ns). Full analysis: [docs/results.md](docs/results.md).

---

## The stacking principle

<p align="center"><img src="docs/images/stacking_principle.svg" width="680" alt="Transistor stacking principle"></p>

When two series transistors are both OFF, the node between them rises to a small $V_x > 0$. The top device then sees a **negative $V_{GS}$**, a **higher $V_{th}$** (body effect) and a **smaller $V_{DS}$** (less DIBL). Each of these lowers subthreshold current exponentially. Derivation and trade-offs: [docs/methodology.md](docs/methodology.md).

---

## Circuit architectures

Full stage-by-stage breakdowns with block diagrams are in **[docs/architecture.md](docs/architecture.md)**.

### 1 · Conventional level shifter

```mermaid
flowchart LR
    VIN([Vin 1.2 V]) --> I1["Inverter PM0/NM0<br/>(VddL)"]
    I1 --> I2["Inverter PM3/NM3<br/>(VddL)"]
    I1 --> L["Cross-coupled latch<br/>PM1/PM2 + NM1/NM2<br/>(VddH)"]
    I2 --> L
    L --> O["Output inverter PM4/NM4<br/>(VddH)"]
    O --> VOUT([Vout 3.3 V])
```

<table>
<tr><th>Existing: 10 T</th><th>Proposed with stacking: 13 T</th></tr>
<tr>
<td><img src="docs/images/schematics/01_conventional.png" alt="Conventional schematic"></td>
<td><img src="docs/images/schematics/04_conventional_stacked.png" alt="Conventional stacked schematic"></td>
</tr>
<tr>
<td><img src="docs/images/waveforms/01_conventional.png" alt="Conventional waveform"></td>
<td><img src="docs/images/waveforms/04_conventional_stacked.png" alt="Conventional stacked waveform"></td>
</tr>
</table>

### 2 · Single-supply level shifter

```mermaid
flowchart LR
    VDDH([VddH]) --> D["Diode NMOS NM1"] --> VS(("virtual<br/>supply"))
    VDDH --> F["Feedback PMOS PM1"] --> VS
    VIN([Vin 1.2 V]) --> I1["Inverter PM0/NM0"]
    VS --> I1
    I1 --> O["Output inverter PM2/NM2<br/>(VddH)"] --> VOUT([Vout])
    VOUT -. gate .-> F
```

<table>
<tr><th>Existing: 6 T</th><th>Proposed with stacking: 8 T</th></tr>
<tr>
<td><img src="docs/images/schematics/02_single_supply.png" alt="Single supply schematic"></td>
<td><img src="docs/images/schematics/05_single_supply_stacked.png" alt="Single supply stacked schematic"></td>
</tr>
<tr>
<td><img src="docs/images/waveforms/02_single_supply.png" alt="Single supply waveform"></td>
<td><img src="docs/images/waveforms/05_single_supply_stacked.png" alt="Single supply stacked waveform"></td>
</tr>
</table>

### 3 · Contention-mitigated level shifter

```mermaid
flowchart LR
    VIN([Vin 1.2 V]) --> I1["Inverter PM0/NM0<br/>(VddL)"]
    I1 --> I2["Inverter PM3/NM3<br/>(VddL)"]
    I1 --> C["Contention-mitigated core<br/>pull-ups PM2/PM5<br/>series PMOS PM1/PM6<br/>pull-downs NM1/NM2"]
    I2 --> C
    C --> O["Output inverter PM4/NM4<br/>(VddH)"]
    O --> VOUT([Vout 3.3 V])
```

<table>
<tr><th>Existing: 12 T</th><th>Proposed with stacking: 15 T</th></tr>
<tr>
<td><img src="docs/images/schematics/03_contention_mitigated.png" alt="CMLS schematic"></td>
<td><img src="docs/images/schematics/06_contention_mitigated_stacked.png" alt="CMLS stacked schematic"></td>
</tr>
<tr>
<td><img src="docs/images/waveforms/03_contention_mitigated.png" alt="CMLS waveform"></td>
<td><img src="docs/images/waveforms/06_contention_mitigated_stacked.png" alt="CMLS stacked waveform"></td>
</tr>
</table>

---

## Design specifications

| Parameter | Value |
|---|---|
| Tool | Cadence Virtuoso (Schematic, ADE) · Spectre |
| High supply `VddH` | 3.3 V |
| Low supply `VddL` | 1.2 V |
| Input | 0 → 1.2 V pulse, 500 ps edges, ≈ 10 ns period |
| Transient window | 100 ns |
| Devices (schematics) | `gpdk090` `nmos1v` / `pmos1v`, L = 100 nm, W = 120 nm, m = 1–4 |
| Process stated in report | TSMC 0.35 µm (see [review notes](docs/report-notes.md#1-technology-node)) |

Measurement method (average power over a period, 50 %–50 % propagation delay) and ADE calculator expressions: [docs/simulation-setup.md](docs/simulation-setup.md).

---

## Repository structure

```
.
├── README.md
├── analysis/
│   ├── compute_metrics.py        # power saving / delay change from data/results.csv
│   ├── plot_results.py           # regenerates docs/images/charts/*.png
│   ├── make_stacking_diagram.py  # regenerates docs/images/stacking_principle.svg
│   └── requirements.txt
├── data/
│   ├── results.csv               # Tables I & II of the report (power in pW, delay in ns)
│   └── derived_metrics.json      # generated
└── docs/
    ├── architecture.md           # stage-by-stage breakdown of all six circuits
    ├── methodology.md            # leakage physics & stacking technique
    ├── simulation-setup.md       # test bench, ADE measurements, open-source re-run guide
    ├── results.md                # results, waveforms, observed output levels
    ├── report-notes.md           # review notes / errata for the report
    ├── report/
    │   └── Level_Shifter_Project_Report.pdf
    └── images/
        ├── schematics/           # original Virtuoso schematic captures (6)
        ├── waveforms/            # original Spectre transient plots (6)
        ├── charts/               # generated comparison charts
        └── stacking_principle.svg
```

## Reproducing the analysis

```bash
pip install -r analysis/requirements.txt
```

```bash
python3 analysis/compute_metrics.py
```

```bash
python3 analysis/plot_results.py
```

To compare new simulation runs, edit `data/results.csv` and re-run the two scripts.

---

## Applications

* **Multi-voltage SoCs**: core ↔ I/O, core ↔ memory and always-on ↔ switchable domains
* **IoT and battery-powered devices**: always-on domain crossings where idle leakage drives battery life
* **Display drivers and data-driver arrays**: hundreds of shifters in parallel, so per-cell leakage adds up
* **Mixed-signal ICs**: logic-level translation between digital control and analog blocks

## Known limitations & future work

* The captured waveforms do not yet show a full 0 → 3.3 V output swing for any topology. Fixing device sizing and supply connections, then re-measuring, is the next step. Details: [docs/report-notes.md](docs/report-notes.md).
* Add exported Spectre netlists (`netlists/*.scs`) and an open-PDK (SKY130) port so the results can be reproduced without Cadence.
* Run corner (SS/FF, −40 °C to 125 °C) and Monte-Carlo analyses. Leakage is very sensitive to both temperature and V<sub>th</sub> variation.
* Report leakage (static) and switching (dynamic) power separately, and add energy-per-transition and EDP.
* Add layout, DRC/LVS-clean views and post-layout (PEX) results.

## References

1. S.-M. Kang, Y. Leblebici, *CMOS Digital Integrated Circuits: Analysis and Design*, 2nd ed., McGraw-Hill, 1999.
2. A. P. Chandrakasan, R. W. Brodersen, "Minimizing power consumption in digital CMOS circuits," *Proceedings of the IEEE*, vol. 83, no. 4, pp. 498–523, 1995.
3. L. Wei, K. Roy, V. De, "Low voltage low power CMOS design techniques for deep submicron ICs," *Proc. 13th International Conference on VLSI Design*, pp. 24–29, 2000.

## Author

**Yash Mehta** (23BEC0056)
Department of Electronics and Communication Engineering, Vellore Institute of Technology, Vellore

Supervised by **Dr. Sandeep Moparthi** · November 2025

## License

Released under the [MIT License](LICENSE). The project report in `docs/report/` remains the work of its author.
