# Exercise notes

1. `RESULT` should equal the signed sum of the two octal data words.
2. `CCS` selects paths in this order: positive, positive zero, negative,
   negative zero. For positive and negative nonzero values, `A` receives the
   absolute value minus one.
3. `XCH` leaves the old memory word in `A`; `MASK` clears every bit not set in
   its operand.
4. The port follows the source's scaled argument and coefficient polynomial,
   but uses a compact `remainder`-based range reduction rather than the
   assembly's `LIMITS`/index control flow.
5. The quantized polynomial should stay within the test tolerance of
   `3e-4` on the sampled inputs. The error varies because each multiply drops
   fractional bits.
6. Answers vary. Record the source file, entry label, state it expects, and
   helper routines it calls before selecting a porting target.
