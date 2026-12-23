# Exercises

These are small experiments for the interpreter and the source archive.

1. Change `LEFT` or `RIGHT` in the addition sample and check the stored result.
2. Try positive zero, negative one, and negative zero as `CCS` operands; note
   which of the four following paths executes.
3. Use `XCH` and `MASK` in a short program, then assert both changed memory
   and the final accumulator value.
4. Compare the `SPCOS`/`SPSIN` source with the fixed-point Python port. Find
   one behavior in the source's range-reduction sequence that the port still
   simplifies.
5. Measure the sine/cosine approximation error across a range of scaled
   inputs. How do truncation and the Q1.14 resolution affect the result?
6. Find another short routine in `Luminary099` and write down its inputs,
   outputs, and dependencies before attempting a port.
