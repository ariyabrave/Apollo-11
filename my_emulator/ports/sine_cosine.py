"""A behavioral Python port of the Luminary single-precision trig routine.

The original routine uses AGC fixed-point arithmetic and its own range
reduction. This version keeps the scaled-at-pi interface but uses a Taylor
polynomial and Python double precision, so results are approximate rather
than bit-for-bit AGC outputs.
"""

import math


def _sin_reduced(angle: float) -> float:
    squared = angle * angle
    return angle * (
        1
        + squared
        * (
            -1 / math.factorial(3)
            + squared
            * (
                1 / math.factorial(5)
                + squared
                * (
                    -1 / math.factorial(7)
                    + squared
                    * (1 / math.factorial(9) - squared / math.factorial(11))
                )
            )
        )
    )


def _fold_for_sine(angle: float) -> tuple[float, float]:
    angle = math.remainder(angle, math.tau)
    sign = 1.0
    if angle > math.pi / 2:
        angle = math.pi - angle
    elif angle < -math.pi / 2:
        angle = -math.pi - angle
    if angle < 0:
        sign = -1.0
        angle = -angle
    return angle, sign


def sin_at_pi(units: float) -> float:
    """Return an approximation to sin(pi * units), where 1 unit represents pi."""
    angle, sign = _fold_for_sine(math.pi * units)
    return sign * _sin_reduced(angle)


def cos_at_pi(units: float) -> float:
    """Return an approximation to cos(pi * units), where 1 unit represents pi."""
    angle, sign = _fold_for_sine(math.pi * units + math.pi / 2)
    return sign * _sin_reduced(angle)
