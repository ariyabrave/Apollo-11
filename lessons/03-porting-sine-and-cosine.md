# 3. Porting the sine/cosine entry points

The original Luminary routine is
[`SINGLE_PRECISION_SUBROUTINES.agc`](../Luminary099/SINGLE_PRECISION_SUBROUTINES.agc).
It provides `SPCOS` and `SPSIN`, accepts arguments scaled at π, range-reduces
the input, and evaluates a polynomial using fixed-point operations. Its
coefficients (`C1/2`, `C3/2`, `C5/2`) are in
[`FIXED_FIXED_CONSTANT_POOL.agc`](../Luminary099/FIXED_FIXED_CONSTANT_POOL.agc).

[`sine_cosine.py`](../my_emulator/ports/sine_cosine.py) is a behavioral Python
port of that interface, not a bit-for-bit translation. One scaled unit means
π radians, so `sin_at_pi(0.5)` is approximately 1. The port uses Python
double-precision values and a Taylor polynomial after angle folding; it does
not reproduce the AGC's word scaling, exact coefficients, instruction
sequence, or rounding. Keeping this difference explicit makes the code a
useful comparison rather than a misleading claim of exact emulation.

## Source walkthrough

The source lines in `SINGLE_PRECISION_SUBROUTINES.agc` map to these steps:

| AGC source | What it does |
| :--------- | :----------- |
| `SPCOS AD HALF` | Adjusts the argument for the cosine entry point before it joins the sine path. |
| `SPSIN TS TEMK` | Saves the incoming argument in the scratch word `TEMK`. |
| `TCF SPT` | Sends the normal entry path to shared processing. |
| `SPT DOUBLE` / `TS TEMK` | Applies the AGC scaling step before polynomial evaluation. |
| `POLLEY` through `AD C1/2` | Evaluates the fixed-point polynomial with the `C5/2`, `C3/2`, and `C1/2` constants. |
| `DDOUBL` / `TS TEMK` | Adjusts the result in the AGC's double-precision representation. |
| `TC Q` | Returns to the caller. |
| `ARG90` | Handles a special boundary case before returning. |

The Python version keeps the scaled-angle interface and the shared sine/cosine
behavior, while replacing the AGC's fixed-point polynomial path with a
double-precision Taylor approximation. The table is a conceptual map, not a
claim that the two instruction sequences produce identical intermediate
values.

The tests check cardinal angles, periodicity, and agreement with Python's
standard-library trigonometry. They verify the modern port's contract, not the
accuracy of the archival transcription.

## Explore

Compare the `SPCOS` entry, which adjusts the argument before entering the
shared sine path, with `SPSIN`. Then inspect the constants in the fixed-fixed
pool and consider what would need to change to preserve AGC precision and
rounding.
