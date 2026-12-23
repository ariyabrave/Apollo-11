"""A fixed-point model of Luminary's single-precision sine/cosine routine.

This follows the source routine's scaled-at-pi interface, octal polynomial
constants, and Horner evaluation. It remains a software model: multiplier
timing, all AGC overflow cases, and the complete assembly range-reduction
sequence are outside its scope.
"""

import math

from my_emulator.agc import decode_word

FRACTION_BITS = 14
SCALE = 1 << FRACTION_BITS
MAX_FIXED = SCALE - 1

# These are the octal constants documented in Luminary099's fixed-fixed pool.
C1_OVER_2 = decode_word(0o31103)
C3_OVER_2 = decode_word(0o65552)
C5_OVER_2 = decode_word(0o01124)


def _multiply_fixed(left: int, right: int) -> int:
    """Multiply Q1.14 values, truncating the discarded fractional bits."""
    product = left * right
    magnitude = abs(product) // SCALE
    return magnitude if product >= 0 else -magnitude


def _reduced_sine_word(units: float) -> int:
    if not math.isfinite(units):
        raise ValueError("angle must be finite")

    reduced = math.remainder(units, 2.0)
    if reduced > 0.5:
        reduced = 1.0 - reduced
    elif reduced < -0.5:
        reduced = -1.0 - reduced

    if reduced == 0.5:
        return MAX_FIXED
    if reduced == -0.5:
        return -MAX_FIXED

    argument = 2 * round(reduced * SCALE)
    argument_squared = _multiply_fixed(argument, argument)
    polynomial = _multiply_fixed(argument_squared, C5_OVER_2) + C3_OVER_2
    polynomial = _multiply_fixed(argument_squared, polynomial) + C1_OVER_2
    result = 2 * _multiply_fixed(argument, polynomial)
    return max(-MAX_FIXED, min(MAX_FIXED, result))


def sin_at_pi(units: float) -> float:
    """Approximate sin(pi * units) using the Luminary polynomial constants."""
    return _reduced_sine_word(units) / SCALE


def cos_at_pi(units: float) -> float:
    """Approximate cos(pi * units) by the sine routine's quarter-turn offset."""
    return sin_at_pi(units + 0.5)
