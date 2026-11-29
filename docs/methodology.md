# Design Methodology: Transistor Stacking for Leakage Reduction

## Why leakage matters in a level shifter

A level shifter spends most of its life idle, holding a static `0` or `1`. While idle, its dynamic power is zero and the dominant loss is **static (leakage) power**. Most of that is subthreshold conduction through transistors that are nominally OFF:

$$
I_{sub} = I_0 \, e^{\frac{V_{GS} - V_{th}}{n V_T}} \left(1 - e^{-\frac{V_{DS}}{V_T}}\right),
\qquad V_{th} = V_{th0} + \gamma\left(\sqrt{2\phi_F + V_{SB}} - \sqrt{2\phi_F}\right) - \eta V_{DS}
$$

Here $V_T = kT/q$, $n$ is the subthreshold slope factor, $\gamma$ is the body-effect coefficient and $\eta$ is the DIBL coefficient.

Level shifters are especially leaky because transistors driven from the low-voltage domain (`VddL` = 1.2 V) sit across the high-voltage domain (`VddH` = 3.3 V). An OFF NMOS therefore often has a large $V_{DS}$, which lowers its threshold through DIBL.

## The stacking effect

<p align="center"><img src="images/stacking_principle.svg" width="720" alt="Single vs stacked OFF transistor"></p>

If one OFF transistor is replaced by two OFF transistors in series, the node between them, $V_x$, settles at a small positive voltage. For the **top** device this has three effects, each of which lowers its subthreshold current exponentially:

1. **Negative gate–source voltage.** $V_{GS} = 0 - V_x < 0$.
2. **Body effect.** $V_{SB} = V_x > 0$ raises $V_{th}$.
3. **Reduced DIBL.** $V_{DS}$ falls from $V_{DD}$ to $V_{DD} - V_x$, so less threshold roll-off.

The bottom device has only $V_x$ across it, so its $V_{DS}$ is very small and the $(1 - e^{-V_{DS}/V_T})$ term shrinks. The two devices settle where their currents are equal, and that current is typically an order of magnitude or more below the single-device leakage.

## How it is applied in this project

The pull-down NMOS of each inverter stage becomes a two-transistor stack with both gates tied together. The ON-state behaviour stays logically identical. When the stack is OFF, it leaks far less.

| Rule | Implementation |
|---|---|
| What is stacked | NMOS pull-downs of the input, intermediate and output inverters |
| Gate connection | Both stacked devices share the original gate net |
| Drive strength | Each stacked device is made wider to roughly preserve ON current. The report describes 1.0 µm → 2 × 0.5 µm; the schematics use multiplier `m = 2` on a 120 nm finger. |
| Gate length | Unchanged (minimum length) |
| PMOS | Unchanged |

### Trade-off

Two series ON transistors have roughly twice the resistance of one device of the same width. Unless the devices are upsized, the stacked pull-down is weaker, so the **falling-edge delay grows**. Stacking also adds internal-node capacitance. The project results show this:

| Topology | Power saving | Delay change |
|---|:-:|:-:|
| Conventional | −19.3 % | +2.8 % |
| Single supply | −99.65 % | +666 % |
| Contention mitigated | −19.6 % | +40.9 % |

So stacking is a clear win where leakage dominates and timing is relaxed. Examples: always-on, low-activity crossings between voltage domains, or IoT and battery-powered SoCs. For speed-critical paths it has to be weighed against the delay penalty.

## Metrics

**Average power** over one input period $T$, summed over every supply in the circuit:

$$
P_{avg} = \frac{1}{T}\int_0^T \sum_{k} V_{DD,k}\, I_{DD,k}(t)\, dt
$$

**Propagation delay** between the 50 % crossings of input and output:

$$
t_{pd} = t_{out(50\%)} - t_{in(50\%)}
$$

with $t_{in(50\%)}$ measured at $0.5 \cdot V_{in,max}$ and $t_{out(50\%)}$ at $0.5 \cdot V_{out,max}$.
