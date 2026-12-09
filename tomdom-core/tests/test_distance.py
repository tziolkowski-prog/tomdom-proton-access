import unittest
from app.main import distance_km


class DistanceTests(unittest.TestCase):
    def test_same_point_is_zero(self):
        self.assertAlmostEqual(distance_km(54.25, 20.8, 54.25, 20.8), 0.0, places=5)

    def test_distance_is_symmetric(self):
        a = distance_km(54.25, 20.8, 54.3, 20.9)
        b = distance_km(54.3, 20.9, 54.25, 20.8)
        self.assertAlmostEqual(a, b, places=8)


if __name__ == "__main__":
    unittest.main()
