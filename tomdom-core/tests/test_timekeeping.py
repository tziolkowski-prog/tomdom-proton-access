import unittest
from fastapi import HTTPException

from app.timekeeping import calculate_hours


class TimekeepingTests(unittest.TestCase):
    def test_regular_shift_with_break(self):
        self.assertEqual(calculate_hours("07:00", "15:30", 30), 8.0)

    def test_overnight_shift(self):
        self.assertEqual(calculate_hours("22:00", "06:00", 30), 7.5)

    def test_break_cannot_equal_or_exceed_shift(self):
        with self.assertRaises(HTTPException):
            calculate_hours("08:00", "16:00", 480)

    def test_short_shift(self):
        self.assertEqual(calculate_hours("08:00", "10:00", 15), 1.75)


if __name__ == "__main__":
    unittest.main()
