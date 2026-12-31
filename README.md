# CMOS Full Adder

I designed this 28-transistor static CMOS full adder in Cadence OrCAD Capture for my VLSI Design class at the University of Bridgeport. The sum and carry outputs matched the truth table for [four input combinations in LTspice](results/ltspice.csv) and [all eight in ngspice](results/ngspice.csv).

In the LTspice schematic below, the sum circuit on the right uses `X` from the carry circuit on the left. Since `X` drives the carry inverter, it’s the complement of `Co`.

![My LTspice schematic with the carry circuit on the left and the sum circuit on the right](docs/schematic.png)

I used a 5 V supply and a channel length of 2 µm for all 28 transistors. The 14 PMOS devices are 9 µm wide and the 14 NMOS devices are 3 µm wide.

## LTspice waveforms

I held each input pattern for 200 ns and stepped through `010 → 111 → 011 → 100`. The traces from top to bottom are A, B, carry-in, carry-out and sum.

![LTspice transient simulation showing A, B, Ci, Co and S over 800 ns](docs/ltspice.png)

At 400 ns, A drops while B and Ci stay high. That changes the result from binary `11` to `10`. The sum drops to 0 and the carry stays at 1. I checked the outputs near the middle of each interval, away from the switching edges. [All four readings](results/ltspice.csv) matched the expected values.

## Stick diagram

I drew the stick diagram for the ten transistors that generate `X`. I found a common Euler path for the two rows. Placing the gates in the order `B – A – Ci – A – B` kept both diffusion strips continuous.

<img src="docs/stick.jpg" alt="My hand-drawn stick diagram for node X" width="600">

## Run the circuit

Open [FullAdder_28T.asc](circuit/FullAdder_28T.asc) in LTspice and run the transient analysis. Keep [the course MOSFET models](circuit/LowpSpiceModel.txt) and [plot settings](circuit/FullAdder_28T.plt) in the same folder as the schematic.

<details>
<summary>Additional ngspice simulation (8 of 8 combinations passed)</summary>

The [ngspice test](circuit/check_8.cir) uses the [same 28 devices](circuit/full_adder.inc) and changes one input at a time. [All eight combinations](results/ngspice.csv) passed.

To repeat the extra check, run these commands from the repository root with ngspice and Python 3.9 or later.

```sh
cd circuit
ngspice -b check_8.cir
cd ..
python3 tools/verify.py circuit/run.dat
```

The [verification script](tools/verify.py) checks that each sampled voltage is within 0.5 V of a supply rail and that `2 × Co + S = A + B + Ci`. It can also read the original LTspice 24.1.9 binary format with `python3 tools/verify.py circuit/FullAdder_28T.raw`. Each run updates its own CSV in `results/`.

For the `111 → 011` transition, the falling edges of A and S crossed 2.5 V about 0.98 ns apart in LTspice and 0.97 ns apart in ngspice. These delays apply to that one transition at 5 V and 27 °C, with a 1 ns input ramp and no added output capacitor.

</details>
