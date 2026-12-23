# 3. Porting the sine/cosine entry points

The original Luminary routine is
[`SINGLE_PRECISION_SUBROUTINES.agc`](../Luminary099/SINGLE_PRECISION_SUBROUTINES.agc).
It provides `SPCOS` and `SPSIN`, accepts arguments scaled at π, range-reduces
the input, and evaluates a polynomial using fixed-point operations. Its
coefficients (`C1/2`, `C3/2`, `C5/2`) are in
[`FIXED_FIXED_CONSTANT_POOL.agc`](../Luminary099/FIXED_FIXED_CONSTANT_POOL.agc).

[`sine_cosine.py`](../my_emulator/ports/sine_cosine.py) models the source's
scaled-at-π input, documented octal coefficients, and fixed-point Horner
polynomial. One scaled unit means π radians. Products are quantized to a
15-bit, Q1.14-style value after each multiplication.

This is closer to the AGC routine, but still not a bit-for-bit translation.
The model uses a compact mathematical range reduction instead of executing
the assembly's full `INDEX`/`LIMITS` path, and it simplifies some AGC
multiplier/overflow details.

## Source walkthrough

The source lines in `SINGLE_PRECISION_SUBROUTINES.agc` map to these steps:

| AGC source | What it does |
| :--------- | :----------- |
| AGC source | What it does |
| :--------- | :----------- |
| `SPCOS AD HALF` | Shifts the cosine input by one-half scaled unit (π/2) before using the sine path. |
| `SPSIN TS TEMK` | Saves the incoming argument in scratch word `TEMK`. |
| `TCF SPT` | Transfers normal entry to shared processing. |
| `SPT DOUBLE` / `TS TEMK` | Doubles the input word used by the polynomial. |
| `EXTEND MP TEMK` / `TS SQ` | Forms the squared polynomial argument. |
| `MP C5/2`, `AD C3/2`, `MP SQ`, `AD C1/2` | Evaluates the coefficient polynomial in Horner form. |
| `MP TEMK` / `DDOUBL` | Multiplies by the argument and applies the final factor of two. |
| `TC Q` | Returns to the caller. |
| `ARG90` | Handles the special quarter-turn boundary. |

The coefficients are stored as octal words in
[`FIXED_FIXED_CONSTANT_POOL.agc`](../Luminary099/FIXED_FIXED_CONSTANT_POOL.agc):
`C1/2 = 31103`, `C3/2 = 65552`, and `C5/2 = 01124`. The Python port decodes
those same one's-complement words and uses a 14-bit fractional scale. Its
intermediate multiply results truncate discarded fractional bits; the unit
boundary is limited to the largest representable positive fixed-point word.

The tests check the four cardinal angles, periodicity, and sampled agreement
with Python's standard-library trigonometry within a fixed-point tolerance.
They validate this model, not the archival transcription or every AGC
overflow/rounding case.

## Explore

Compare the `SPCOS` entry, which adjusts the argument before entering the
shared sine path, with `SPSIN`. Trace the coefficient operations against the
Python Horner evaluation. Then consider how to replace the model's compact
range reduction with the original `LIMITS` and index behavior.
