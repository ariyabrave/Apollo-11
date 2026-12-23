import math
import unittest

from my_emulator.ports.sine_cosine import cos_at_pi, sin_at_pi


class SineCosinePortTests(unittest.TestCase):
    def test_cardinal_angles(self):
        self.assertAlmostEqual(sin_at_pi(0), 0.0, places=12)
        self.assertAlmostEqual(sin_at_pi(0.5), 1.0, delta=1 / 16384)
        self.assertAlmostEqual(sin_at_pi(1), 0.0, places=12)
        self.assertAlmostEqual(cos_at_pi(0), 1.0, delta=1 / 16384)
        self.assertAlmostEqual(cos_at_pi(0.5), 0.0, places=12)
        self.assertAlmostEqual(cos_at_pi(1), -1.0, delta=1 / 16384)

    def test_periodicity_and_symmetry(self):
        for units in (-3.75, -1.2, -0.3, 0.2, 0.9, 2.4):
            with self.subTest(units=units):
                self.assertAlmostEqual(
                    sin_at_pi(units), math.sin(math.pi * units), delta=3e-4
                )
                self.assertAlmostEqual(
                    cos_at_pi(units), math.cos(math.pi * units), delta=3e-4
                )

    def test_fixed_point_error_stays_within_tolerance_over_multiple_cycles(self):
        for index in range(-2000, 2001):
            units = index / 1000
            with self.subTest(units=units):
                self.assertAlmostEqual(
                    sin_at_pi(units), math.sin(math.pi * units), delta=3e-4
                )
                self.assertAlmostEqual(
                    cos_at_pi(units), math.cos(math.pi * units), delta=3e-4
                )

    def test_non_finite_angles_are_rejected(self):
        for units in (math.inf, -math.inf, math.nan):
            with self.subTest(units=units):
                with self.assertRaisesRegex(ValueError, "angle must be finite"):
                    sin_at_pi(units)


if __name__ == "__main__":
    unittest.main()
