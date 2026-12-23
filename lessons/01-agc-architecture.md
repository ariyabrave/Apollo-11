# 1. A tiny computer with a big job

The Apollo Guidance Computer (AGC) was not a modern CPU with an operating
system and a large memory. Its programs operated on a small set of registers,
fixed-point words, and explicitly scheduled work. This project focuses on the
fixed-fixed instruction subset used by the demo in
[`my_emulator/programs/add_pair.agc`](../my_emulator/programs/add_pair.agc).

The interpreter models a 15-bit one's-complement word, the `A` accumulator,
the `Q` return register, labeled memory, and a few control/data-transfer
instructions. It does **not** emulate banks, interrupts, erasable-memory
timing, the interpreter for interpretive instructions, or the complete AGC
instruction set.

The original source is preserved in [`Luminary099`](../Luminary099/README.md)
and [`Comanche055`](../Comanche055/README.md). Those files are archival
transcriptions; the small runnable program in this project is a teaching
example, not a transcription of a flight routine.

## Try it

From the repository root:

```sh
python3 -m my_emulator.agc my_emulator/programs/add_pair.agc
```

The demo calls `ADDPAIR`, adds two words, stores the result, and returns via
`Q`. It should report `RESULT = 3`.
