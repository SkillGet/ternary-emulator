import unittest
from src.ternary.trit import Trit


class TestTrit(unittest.TestCase):
    def test_valid_values(self):
        for v in (-1, 0, 1):
            self.assertEqual(Trit(v).value, v)

    def test_invalid_value_raises(self):
        with self.assertRaises(ValueError):
            Trit(2)
        with self.assertRaises(ValueError):
            Trit(-5)

    def test_negate(self):
        self.assertEqual(Trit(1).negate(), Trit(-1))
        self.assertEqual(Trit(0).negate(), Trit(0))
        self.assertEqual(Trit(-1).negate(), Trit(1))

    def test_add_no_carry(self):
        self.assertEqual(Trit(0).add(Trit(0)), (Trit(0), Trit(0)))
        self.assertEqual(Trit(1).add(Trit(-1)), (Trit(0), Trit(0)))
        self.assertEqual(Trit(1).add(Trit(0)), (Trit(1), Trit(0)))

    def test_add_with_carry(self):
        # 1 + 1 = 2 = -1 + 3*1  -> digit=-1, carry=1
        self.assertEqual(Trit(1).add(Trit(1)), (Trit(-1), Trit(1)))
        # -1 + -1 = -2 = 1 + 3*(-1) -> digit=1, carry=-1
        self.assertEqual(Trit(-1).add(Trit(-1)), (Trit(1), Trit(-1)))

    def test_symbol(self):
        self.assertEqual(Trit(-1).symbol(), "-")
        self.assertEqual(Trit(0).symbol(), "0")
        self.assertEqual(Trit(1).symbol(), "+")


if __name__ == "__main__":
    unittest.main()
