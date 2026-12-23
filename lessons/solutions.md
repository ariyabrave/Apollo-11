# Exercise notes

1. The demo reads the octal words at `LEFT` and `RIGHT`; `RESULT` should equal
   their sum as a signed integer.
2. In 15-bit one's complement, `OCT 37776` represents -1. Its one's
   complement is +1. Add a focused unit test rather than relying only on the
   command-line example.
3. `TCF START` never reaches `HALT`; `AGC.run(max_steps=...)` should raise a
   `RuntimeError` when the limit is reached.
4. The Python port uses a Taylor polynomial and double precision. It omits the
   original's fixed-point scaling, coefficients, instruction sequence, and
   rounding behavior.
5. Answers vary. A good first candidate has a short entry point and few
   external dependencies; record the exact AGC file and labels you plan to
   study.
