# 28-transistor CMOS full adder

I built a one-bit static CMOS full adder in LTspice for my VLSI Design course at the University of Bridgeport. The original assignment called for four input patterns. To check the other four, I ran a second test in ngspice using the same 28 transistors and Level 3 MOSFET models.

**All eight input combinations produced the expected sum and carry.** The plot shows the order I tested them in. Each label gives A, B and carry-in (Ci), from left to right.

![Eight simulated input combinations with carry and sum outputs](docs/eight-vectors.png)

## Checking the outputs

The first LTspice run changed several inputs together at two of the three boundaries. For the second run I chose a Gray-code sequence so only one input changes at a time. This makes it easier to trace an output transition back to the input that caused it.

| Run | Input sequence | Settled outputs | Data |
| --- | --- | --- | --- |
| Original LTspice 24.1.9 | 010 → 111 → 011 → 100 | 4/4 correct | [Samples](results/ltspice.csv) · [Waveforms](docs/ltspice.png) |
| Additional ngspice 44.2 | 000 → 001 → 101 → 111 → 011 → 010 → 110 → 100 | 8/8 correct | [Samples](results/ngspice.csv) · [Test circuit](circuit/check_8.cir) |

The [checker](tools/verify.py) takes the saved point closest to the middle of each 200 ns interval. It checks the input pattern, requires each signal to be within 0.5 V of either rail and tests the arithmetic identity `2 × Co + S = A + B + Ci`. The CSV files include the actual sample times and output voltages.

### Timing one transition

Both runs include **111 → 011**. With B and Ci held high, Co stays high and S follows A from high to low. I measured the time between the falling 2.5 V crossings of A and S using linear interpolation between saved points.

![Falling edges of A and S from ngspice at 50 percent of the supply](docs/delay.png)

The delay was **0.978 ns in LTspice** and **0.973 ns in ngspice** at 5 V and 27 °C, with a 1 ns input ramp and no added output capacitor. These numbers describe one transition. Other paths, loads and operating conditions could give different delays.

## Circuit

![Original 28-transistor LTspice schematic](docs/schematic.png)

The carry network generates X, the complement of Co. An inverter produces Co, and the sum network reuses X. In Boolean notation:

- `Co = (A & B) | (Ci & (A | B))`
- `S = (X & (A | B | Ci)) | (A & B & Ci) = A ^ B ^ Ci`

The 14 PMOS devices have W/L = 9 µm / 2 µm and their bodies connect to VDD. The 14 NMOS devices have W/L = 3 µm / 2 µm and their bodies connect to ground. The [SPICE device list](circuit/full_adder.inc) uses the node names from the LTspice netlist.

### Layout sketch for X

I used the common Euler order **B – A – Ci – A – B** to keep both diffusion strips continuous across the ten transistors in the carry network. The carry inverter and the sum network are outside this sketch.

[Hand-drawn stick diagram](docs/stick.jpg) · [Color reference with layer labels](docs/x-block.png)

![Hand-drawn stick diagram for the carry network](docs/stick.jpg)

## Reproduce the checks

**ngspice** · From the repository root, run the following commands with ngspice and Python 3.9 or later. The check uses Python's standard library.

```sh
cd circuit
ngspice -b check_8.cir
cd ..
python3 tools/verify.py circuit/run.dat
```

To regenerate the two ngspice figures, install Matplotlib and run `python3 tools/plot.py`.

**LTspice** · Open [FullAdder_28T.asc](circuit/FullAdder_28T.asc) in LTspice, keeping the model and plot files in the same directory. Run the transient analysis. The plot settings display A, B, Ci, Co and S. To check a saved run, use `python3 tools/verify.py circuit/FullAdder_28T.raw` from the repository root. The reader expects the interleaved binary transient format used by LTspice 24.1.9 on Windows.

Each check refreshes its corresponding CSV in `results/`. The schematic implements the topology assigned in the Fall 2026 VLSI Design project. [LowpSpiceModel.txt](circuit/LowpSpiceModel.txt) contains the course-supplied MbreakN and MbreakP model parameters.
