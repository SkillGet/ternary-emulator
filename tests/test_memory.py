"""Тесты троичной памяти."""
import unittest
from src.ternary.trit import Trit
from src.ternary.memory import Memory


class TestMemory(unittest.TestCase):
    def setUp(self):
        self.mem = Memory(10)

    def test_initial_state(self):
        # Вся память инициализирована нулями
        for i in range(10):
            self.assertEqual(self.mem.read(i), Trit(0))

    def test_size_property(self):
        self.assertEqual(self.mem.size, 10)

    def test_invalid_size_raises(self):
        with self.assertRaises(ValueError):
            Memory(0)
        with self.assertRaises(ValueError):
            Memory(-5)

    def test_write_and_read(self):
        self.mem.write(3, Trit(1))
        self.assertEqual(self.mem.read(3), Trit(1))

    def test_out_of_range_read_raises(self):
        with self.assertRaises(IndexError):
            self.mem.read(10)
        with self.assertRaises(IndexError):
            self.mem.read(-1)

    def test_out_of_range_write_raises(self):
        with self.assertRaises(IndexError):
            self.mem.write(10, Trit(1))
        with self.assertRaises(IndexError):
            self.mem.write(-1, Trit(1))

    def test_clear(self):
        self.mem.write(5, Trit(1))
        self.mem.clear()
        for i in range(10):
            self.assertEqual(self.mem.read(i), Trit(0))

    def test_dump(self):
        self.mem.write(2, Trit(1))
        self.mem.write(4, Trit(-1))
        self.assertEqual(self.mem.dump(), "00+0-00000")

    def test_dump_partial(self):
        self.mem.write(2, Trit(1))
        self.assertEqual(self.mem.dump(0, 5), "00+00")


class TestMultiBitWords(unittest.TestCase):
    """Тесты поддержки многобитных слов (3 трита = диапазон [-13, +13])."""

    def setUp(self):
        self.mem = Memory(20)

    def test_write_read_small_positive(self):
        # 5 = 1*3 + (-1)*1 -> [0][+][-] в 3 тритах
        self.mem.write_int(0, 5, 3)
        self.assertEqual(self.mem.read_int(0, 3), 5)

    def test_write_read_negative(self):
        # -5 в 3 тритах
        self.mem.write_int(0, -5, 3)
        self.assertEqual(self.mem.read_int(0, 3), -5)

    def test_write_read_zero(self):
        self.mem.write_int(0, 0, 3)
        self.assertEqual(self.mem.read_int(0, 3), 0)

    def test_large_number(self):
        # 40 требует 4 тритов (диапазон [-40, +40])
        self.mem.write_int(0, 40, 4)
        self.assertEqual(self.mem.read_int(0, 4), 40)

    def test_boundary_values(self):
        # Максимум/минимум для 3 тритов: +/-13
        for v in [13, -13, 12, -12]:
            self.mem.clear()
            self.mem.write_int(0, v, 3)
            self.assertEqual(self.mem.read_int(0, 3), v, f"Failed for {v}")

    def test_overflow_protection(self):
        with self.assertRaises(IndexError):
            self.mem.write_int(18, 100, 3)  # не хватит места


if __name__ == "__main__":
    unittest.main()
