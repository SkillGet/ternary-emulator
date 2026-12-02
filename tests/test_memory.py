import unittest
from src.ternary.trit import Trit
from src.ternary.memory import Memory


class TestMemory(unittest.TestCase):
    def test_create_memory(self):
        mem = Memory(10)
        self.assertEqual(mem.size, 10)

    def test_invalid_size_raises(self):
        with self.assertRaises(ValueError):
            Memory(0)
        with self.assertRaises(ValueError):
            Memory(-5)

    def test_initial_values_are_zero(self):
        mem = Memory(5)
        for i in range(5):
            self.assertEqual(mem.read(i), Trit(0))

    def test_write_and_read(self):
        mem = Memory(5)
        mem.write(2, Trit(1))
        self.assertEqual(mem.read(2), Trit(1))
        # Остальные должны остаться нулями
        self.assertEqual(mem.read(0), Trit(0))
        self.assertEqual(mem.read(4), Trit(0))

    def test_out_of_range_read_raises(self):
        mem = Memory(5)
        with self.assertRaises(IndexError):
            mem.read(5)
        with self.assertRaises(IndexError):
            mem.read(-1)

    def test_out_of_range_write_raises(self):
        mem = Memory(5)
        with self.assertRaises(IndexError):
            mem.write(5, Trit(1))
        with self.assertRaises(IndexError):
            mem.write(-1, Trit(1))

    def test_clear(self):
        mem = Memory(5)
        mem.write(0, Trit(1))
        mem.write(4, Trit(-1))
        mem.clear()
        for i in range(5):
            self.assertEqual(mem.read(i), Trit(0))

    def test_dump(self):
        mem = Memory(5)
        mem.write(0, Trit(1))
        mem.write(1, Trit(0))
        mem.write(2, Trit(-1))
        mem.write(3, Trit(1))
        mem.write(4, Trit(0))
        self.assertEqual(mem.dump(), "+0-+0")

    def test_dump_with_range(self):
        mem = Memory(5)
        mem.write(0, Trit(1))
        mem.write(1, Trit(-1))
        mem.write(2, Trit(0))
        mem.write(3, Trit(1))
        mem.write(4, Trit(-1))
        self.assertEqual(mem.dump(1, 4), "-0+")


if __name__ == "__main__":
    unittest.main()
