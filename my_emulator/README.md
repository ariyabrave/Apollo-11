# My AGC emulator

This directory is my hands-on learning project, separate from the archival
Comanche055 and Luminary099 transcriptions. It currently has two parts:

- `agc.py`: a small interpreter for a clearly limited subset of fixed-fixed
  AGC instructions.
- `ports/`: a behavioral Python port of the Luminary single-precision
  sine/cosine routine's fixed-point polynomial.

## Run the demo

From the repository root:

```sh
python3 -m my_emulator.agc my_emulator/programs/add_pair.agc
```

The program calls a tiny addition routine, stores `3` in `RESULT`, returns
through `Q`, and stops at the simulator-only `HALT` pseudo-instruction.

For a loop and conditional skips:

```sh
python3 -m my_emulator.agc my_emulator/programs/countdown.agc
```

The countdown routine uses `CCS` to distinguish positive values from zero,
decrements its counter, and increments a completed-pass count.

Run tests with:

```sh
python3 -m unittest discover -s my_emulator/tests -t .
```

## Supported subset and limits

The interpreter supports `AD`, `CA`, `CCS`, `CS`, `INCR`, `MASK`, `NOOP`,
`TC`, `TCF`, `TS`, and `XCH`, plus octal data (`OCT`). Words use a simplified
15-bit one's-complement model. `HALT` is provided for demos and is **not** an
AGC opcode. This is not a yaYUL replacement and does not model bank
switching, interrupts, I/O, interpretive instructions, timing, or the full
AGC architecture. The original source remains the authority for historical
behavior.
