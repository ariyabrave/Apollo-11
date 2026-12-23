# 2. Reading the miniature interpreter

Start with [`add_pair.agc`](../my_emulator/programs/add_pair.agc):

```text
START   TC      ADDPAIR
DONE    HALT
ADDPAIR CA      LEFT
        AD      RIGHT
        TS      RESULT
        TC      Q
```

`TC ADDPAIR` saves the next instruction address in `Q` before transferring
control. The routine loads `LEFT` into `A`, adds `RIGHT`, stores the sum in
`RESULT`, and clears `A` as part of `TS`. `TC Q` transfers control back to
`DONE`.

The interpreter in [`agc.py`](../my_emulator/agc.py) is deliberately small:

- `Program.assemble` maps labels and octal data words.
- `AGC.run` fetches one instruction at a time and enforces a step limit.
- `encode_word`, `decode_word`, and `add_words` implement 15-bit
  one's-complement words and end-around-carry addition.
- `CCS` sets `A` to the absolute operand minus one and selects one of four
  paths based on positive, positive zero, negative, or negative zero.
- `INCR`, `XCH`, and `MASK` update, exchange, or filter data words.

Try [`countdown.agc`](../my_emulator/programs/countdown.agc) to see `CCS`
control a loop. Positive `COUNT` values enter the decrement path; zero skips
that path and exits. The interpreter retains the sign bit internally so it
can distinguish positive zero from negative zero during the four-way skip.

The demo's `HALT` is a simulator-only convenience; the AGC has no instruction
with that name. Unsupported instructions fail explicitly instead of silently
doing nothing. This boundary is intentional: it keeps this interpreter useful
for learning without suggesting it can run the archival Luminary or Comanche
programs.

## Try changing it

Change one of the octal constants in either demo and rerun it. Then add a test
before adding a new instruction. For example, `CS` complements the stored
word, while `TCF` transfers control without changing `Q`.
