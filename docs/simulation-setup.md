# Simulation Setup

All simulations were run in **Cadence Virtuoso (ADE) with the Spectre simulator**.

## Test bench

The values below come from the source instances in the schematics.

| Parameter | Value |
|---|---|
| High supply `VddH` | 3.3 V (`vdc`) |
| Low supply `VddL` | 1.2 V (`vdc`) |
| Input `Vin` | `vpulse`: v1 = 0 V, v2 = 1.2 V, rise time 500 ps |
| Input period | ≈ 10 ns (10 cycles visible in the 100 ns window) |
| Analysis | Transient, 0 – 100 ns |
| Probed nets | `/Vin`, `/Vout` |
| Device models (as drawn) | `gpdk090_nmos1v` / `gpdk090_pmos1v` |
| Device geometry (as drawn) | L = 100 nm, W = 120 nm, multiplier m = 1 / 2 / 4 |

> The report text describes a TSMC 0.35 µm process with µm-scale widths. The schematics themselves use the Cadence GPDK 90 nm library. See [report-notes.md](report-notes.md).

## Measuring power in ADE

Average power drawn from a supply (Calculator → *average* on the source current). Spectre's source current is positive into the `+` terminal, hence the minus sign:

```
-3.3 * average(i("/V0/PLUS" ?result "tran"))      ; VddH
-1.2 * average(i("/V1/PLUS" ?result "tran"))      ; VddL
```

For dual-supply circuits, **add both terms**. Use a whole number of input periods for the averaging window, e.g. with `clip(...)`, so a partial cycle does not bias the result.

## Measuring delay in ADE

```
delay(?wf1 v("/Vin" ?result "tran")  ?value1 0.6  ?edge1 "rising" ?nth1 1
      ?wf2 v("/Vout" ?result "tran") ?value2 1.65 ?edge2 "rising" ?nth2 1)
```

Use `?edge "falling"` to get the falling-edge delay. Reporting the **worst** of the rising and falling delays, or their average, is good practice. Stacked pull-downs mostly slow the falling transition.

## Reproducing in an open-source flow

The Virtuoso cellviews are not part of this repository. To re-run the circuits outside Cadence:

1. Export a netlist from each schematic. In ADE: **Simulation → Netlist → Create**. In ADE Assembler/Explorer: **Simulation → Netlist → Display**.
2. Commit the `.scs` files under a `netlists/` directory.
3. For ngspice or Xyce, swap the GPDK models for an open PDK such as SkyWater SKY130 (`sky130_fd_pr__nfet_01v8` / `pfet_g5v0d10v5` for the 3.3 V domain), and re-size the devices.

The metric formulas in [methodology.md](methodology.md) and the comparison scripts in [`analysis/`](../analysis) work unchanged with new results. Edit [`data/results.csv`](../data/results.csv) and re-run.
