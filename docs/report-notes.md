# Review Notes on the Report

While turning the report into this repository, I cross-checked its text against its own schematics, waveforms and tables. The points below are worth fixing in a future revision of the report or of the simulations. Each one cites where it can be seen.

## 1. Technology node

| Source | Says |
|---|---|
| Report, Sections 4, 7, 8 | TSMC 0.35 µm CMOS, MOSIS 0.35 µm rules, L = 0.35 µm, Wn = 0.5–1.0 µm, Wp = 2.5 µm |
| All six schematics (Figs 1–4) | `gpdk090_nmos1v` / `gpdk090_pmos1v` (Cadence **GPDK 90 nm**), L = 100 nm, W = 120 nm, m = 1/2/4 |

**Suggestion:** state the process that was actually simulated. Note also that `nmos1v`/`pmos1v` are thin-oxide 1 V core devices. Putting them across a 3.3 V supply exceeds their rating. A thick-oxide I/O device (e.g. `nmos2v`/`pmos2v` in GPDK090) is the usual choice for the VddH side.

## 2. Supply and input voltages

| Quantity | Report text | Schematics / waveforms |
|---|---|---|
| VddL | 1.2 V (Sec. 4 table); **2.2 V** (Sec. 5, Sec. 7 formula) | 1.2 V |
| Input amplitude | **1.6 V** (abstract) | 1.2 V (source); Fig. 5(a) shows ≈ 1.0 V |

## 3. Output swing

The abstract says *"Output level of 3.3 V has been obtained … for all proposed circuits"*. The waveforms (Figs 5–8) do not show this:

* **Conventional** (with and without stacking): `Vout` does not toggle. It decays slowly from about 3.0 V to about 2.1–2.3 V across the 100 ns window. This points to the latch never flipping, i.e. the 1.2 V-driven NMOS cannot overpower the PMOS load. Sizing the pull-downs up and/or the PMOS loads down usually fixes it.
* **Single supply**: `Vout` swings only 0 → 0.85 V (1.1 V when stacked). Check the output inverter's supply and the feedback PMOS connection.
* **CMLS**: `Vout` swings 2.6 → 3.3 V (3.0 → 3.3 V when stacked). In the schematic, the top pull-ups PM2/PM5 are tied to a pin labelled **`VddL`** rather than `VddH`, which would cause exactly this.

Because the outputs are not switching fully, part of the measured power difference may come from circuits sitting in a different static state, not from leakage reduction alone. Re-measure after the swing is fixed.

## 4. "Little concession in delay"

The tables show the delay penalty is not small for two of the three circuits:

| Topology | Delay change |
|---|:-:|
| Conventional | +2.8 % |
| Single supply | **+666 %** (0.335 → 2.564 ns) |
| CMLS | **+40.9 %** (0.392 → 0.552 ns) |

## 5. Size of the power savings

Table I is in **pW** and Table II is in **nW**. Read quickly, the conventional result looks like a 1000× improvement, but 0.49833 nW = 498.33 pW, so the real saving is **19.3 %**. The CMLS saving is 19.6 %. Only the single-supply circuit improves by more than an order of magnitude (286×). Using one unit in both tables would avoid confusion.

## 6. Editorial

* Section 5 repeats the "Fig. 3 shows modified single supply level shifter…" paragraph twice.
* Section 4's list numbering puts "The analysed circuits include:" as item 1, and items 2/3 run together.
* Section 7 labels both formulas "(a)".
* Section 7 text refers to "Fig. 6 (a) and (b)" and "Fig. 7 (a) and (b)" for power/delay charts. Those figures are waveforms, and the charts announced as Figures 9 and 10 do not appear. (This repo adds them as [`images/charts/`](images/charts).)
* Section 8 says parasitic extraction was done with **Calibre DRC**. DRC checks rules; extraction is Calibre **PEX/xACT** (or Quantus). No layout screenshots, DRC/LVS reports or post-layout numbers are included, so the "< 5 % deviation" claim is not yet backed by evidence in the report.
* The literature review cites Hanchate & Ranganathan, Abdelhamid et al. and Chen et al., but the reference list has only three entries and leaves these out.
* Reference [1] reads "CMOS Digital Digital Integrated Circuits". It should be *CMOS Digital Integrated Circuits: Analysis and Design*, Kang & Leblebici. Reference [3] ends in a stray "s".
