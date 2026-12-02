import unittest
from src.ternary.trit import Trit
from src.ternary.alu import TernaryALU as ALU


class TestALU(unittest.TestCase):
    def test_min(self):
        self.assertEqual(ALU.min(Trit(1), Trit(-1)), Trit(-1))
        self.assertEqual(ALU.min(Trit(0), Trit(1)), Trit(0))

    def test_max(self):
        self.assertEqual(ALU.max(Trit(1), Trit(-1)), Trit(1))
        self.assertEqual(ALU.max(Trit(0), Trit(-1)), Trit(0))

    def test_any(self):
        # Противоположные -> 0
        self.assertEqual(ALU.any(Trit(1), Trit(-1)), Trit(0))
        # С нулём -> второй аргумент
        self.assertEqual(ALU.any(Trit(0), Trit(1)), Trit(1))
        # Одинаковые знаки -> этот знак
        self.assertEqual(ALU.any(Trit(1), Trit(1)), Trit(1))

    def test_sum_vector(self):
        # 1 0 + 0 1 = 1 1
        a = [Trit(1), Trit(0)]
        b = [Trit(0), Trit(1)]
        self.assertEqual(ALU.sum_vector(a, b), [Trit(1), Trit(1)])

    def test_sum_vector_with_carry(self):
        # 1 + 1 = -1 с переносом 1 -> [1, -1]
        a = [Trit(1)]
        b = [Trit(1)]
        self.assertEqual(ALU.sum_vector(a, b), [Trit(1), Trit(-1)])


if __name__ == "__main__":
    unittest.main()
