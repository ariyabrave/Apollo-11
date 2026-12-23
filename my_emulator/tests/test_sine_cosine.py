import math
import unittest

from my_emulator.ports.sine_cosine import cos_at_pi, sin_at_pi


class SineCosinePortTests(unittest.TestCase):
    def test_cardinal_angles(self):
        self.assertAlmostEqual(sin_at_pi(0), 0.0, places=12)
        self.assertAlmostEqual(sin_at_pi(0.5), 1.0, delta=1e-6)
        self.assertAlmostEqual(sin_at_pi(1), 0.0, places=12)
        self.assertAlmostEqual(cos_at_pi(0), 1.0, delta=1e-6)
        self.assertAlmostEqual(cos_at_pi(0.5), 0.0, places=12)
        self.assertAlmostEqual(cos_at_pi(1), -1.0, delta=1e-6)

    def test_periodicity_and_symmetry(self):
        for units in (-3.75, -1.2, -0.3, 0.2, 0.9, 2.4):
            with self.subTest(units=units):
                self.assertAlmostEqual(sin_at_pi(units), math.sin(math.pi * units), places=7)
                self.assertAlmostEqual(cos_at_pi(units), math.cos(math.pi * units), places=7)


if __name__ == "__main__":
    unittest.main()
