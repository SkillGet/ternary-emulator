"""Тесты слово-арифметики (word operations)."""
import unittest
from src.ternary.trit import Trit
from src.ternary.memory import Memory
from src.ternary.core import (
    Core, OP_HALT, OP_LOADW_CONST, OP_ADDW, OP_CMPW, OP_SEXTW,
    OP_LOADI, OP_LOAD_CONST_ONE,
)
from src.ternary.assembler import assemble


class TestWordOps(unittest.TestCase):
    def setUp(self):
        self.mem = Memory(40)
        self.cpu = Core(self.mem)

    def test_loadw_const(self):
        prog = [(OP_LOADW_CONST, 0, 22), (OP_HALT,)]
        self.cpu.load_program(prog)
        self.cpu.run()
        self.assertEqual(self.mem.read_int(0, 4), 22)

    def test_loadw_const_range_check(self):
        prog = [(OP_LOADW_CONST, 0, 100), (OP_HALT,)]
        self.cpu.load_program(prog)
        with self.assertRaises(ValueError):
            self.cpu.run()

    def test_addw(self):
        self.mem.write_int(0, 20, 4)
        self.mem.write_int(4, 2, 4)
        prog = [(OP_ADDW, 0, 4), (OP_HALT,)]
        self.cpu.load_program(prog)
        self.cpu.run()
        self.assertEqual(self.mem.read_int(0, 4), 22)

    def test_cmpw_sets_flag(self):
        self.mem.write_int(0, 3, 4)
        self.mem.write_int(4, 4, 4)
        prog = [(OP_CMPW, 0, 4), (OP_HALT,)]
        self.cpu.load_program(prog)
        self.cpu.run()
        self.assertEqual(self.cpu.flag, Trit(-1))

    def test_sextw(self):
        self.mem.write(10, Trit(-1))
        prog = [(OP_SEXTW, 0, 10), (OP_HALT,)]
        self.cpu.load_program(prog)
        self.cpu.run()
        self.assertEqual(self.mem.read_int(0, 4), -1)

    def test_address_computation_chain(self):
        # base=20, i=2 -> addr=22; LOADI читает mem[22]
        self.mem.write(22, Trit(-1))
        prog = [
            (OP_LOADW_CONST, 0, 20),
            (OP_LOADW_CONST, 4, 2),
            (OP_ADDW, 0, 4),
            (OP_LOADI, 0),
            (OP_HALT,),
        ]
        self.cpu.load_program(prog)
        self.cpu.run()
        self.assertEqual(self.cpu.acc, Trit(-1))

    def test_assembler_two_args(self):
        program = assemble("ADDW 0, 4\nHALT")
        self.assertEqual(program, [(OP_ADDW, 0, 4), (OP_HALT,)])


if __name__ == "__main__":
    unittest.main()
