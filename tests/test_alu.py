import unittest

from alu import sqrt


class TestSqrt(unittest.TestCase):

    def test_perfect_squares(self):
        for value, root in [(0, 0), (1, 1), (4, 2), (49, 7), (144, 12)]:
            with self.subTest(value=value):
                self.assertEqual(sqrt(value), root)

    def test_rounds_down(self):
        for value, root in [(2, 1), (10, 3), (99, 9), (511, 22)]:
            with self.subTest(value=value):
                self.assertEqual(sqrt(value), root)


if __name__ == "__main__":
    unittest.main()
