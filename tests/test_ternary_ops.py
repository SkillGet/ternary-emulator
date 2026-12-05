"""Тесты троично-специфичных операций MIN/MAX/CONS/OUT."""
import unittest
from itertools import product
from src.ternary.trit import Trit
from src.ternary.memory import Memory
from src.ternary.core import (
    Core, OP_HALT, OP_MIN, OP_MAX, OP_CONS, OP_OUT,
    OP_DOT_PROD,
    OP_LOAD_CONST_ONE, OP_LOAD_CONST_NEG, OP_LOAD_CONST_ZERO,
)
from src.ternary.assembler import assemble


class TestTernaryOps(unittest.TestCase):
    def setUp(self):
        self.mem = Memory(20)
        self.cpu = Core(self.mem)

    def _const_instr(self, a):
        if a == 1:
            return (OP_LOAD_CONST_ONE,)
        if a == -1:
            return (OP_LOAD_CONST_NEG,)
        return (OP_LOAD_CONST_ZERO,)

    def _run_binop(self, op, a, b):
        self.mem.write(5, Trit(b))
        prog = [self._const_instr(a), (op, 5), (OP_HALT,)]
        self.cpu.load_program(prog)
        self.cpu.run()
        return self.cpu.acc.value

    def test_min_table(self):
        for a, b in product((-1, 0, 1), repeat=2):
            self.assertEqual(self._run_binop(OP_MIN, a, b), min(a, b), f"min({a},{b})")

    def test_max_table(self):
        for a, b in product((-1, 0, 1), repeat=2):
            self.assertEqual(self._run_binop(OP_MAX, a, b), max(a, b), f"max({a},{b})")

    def test_cons_table(self):
        for a, b in product((-1, 0, 1), repeat=2):
            expected = a if a == b else 0
            self.assertEqual(self._run_binop(OP_CONS, a, b), expected, f"cons({a},{b})")

    def test_out_buffer(self):
        prog = [
            (OP_LOAD_CONST_ONE,), (OP_OUT,),
            (OP_LOAD_CONST_NEG,), (OP_OUT,),
            (OP_HALT,),
        ]
        self.cpu.load_program(prog)
        self.cpu.run()
        self.assertEqual(self.cpu.output, ['+', '-'])

    def test_median_via_assembler(self):
        # median(a,b,c) = max(min(a,b), min(max(a,b), c))
        cases = [(-1, 0, 1, 0), (1, 1, -1, 1), (0, -1, -1, -1), (1, 0, 0, 0)]
        for a, b, c, expected in cases:
            self.mem.clear()
            self.mem.write(0, Trit(a))
            self.mem.write(1, Trit(b))
            self.mem.write(2, Trit(c))
            prog = assemble("""
                LOAD 0
                MIN 1
                STORE 10
                LOAD 0
                MAX 1
                STORE 11
                LOAD 11
                MIN 2
                STORE 12
                LOAD 10
                MAX 12
                STORE 13
                LOAD 13
                OUT
                HALT
            """)
            self.cpu.load_program(prog)
            self.cpu.run()
            self.assertEqual(self.cpu.output, [Trit(expected).symbol()],
                             f"median({a},{b},{c})")


if __name__ == "__main__":
    unittest.main()


class TestDotProd(unittest.TestCase):
    """Скалярное произведение весов и входов — основа нейросетевого слоя."""

    def setUp(self):
        self.mem = Memory(30)
        self.cpu = Core(self.mem)

    def test_dot_prod_positive(self):
        # weights = [+1, 0, +1], inputs = [5, 10, 3] -> 1*5 + 0*10 + 1*3 = 8 -> sign = +1
        self.mem.write(0, Trit(1))
        self.mem.write(1, Trit(0))
        self.mem.write(2, Trit(1))
        self.mem.write_int(10, 5, 4)
        self.mem.write_int(14, 10, 4)
        self.mem.write_int(18, 3, 4)
        prog = [(OP_DOT_PROD, 0, 10, 3), (OP_HALT,)]
        self.cpu.load_program(prog)
        self.cpu.run()
        self.assertEqual(self.cpu.acc.value, 1)

    def test_dot_prod_negative(self):
        # weights = [-1, -1], inputs = [10, 10] -> -20 -> sign = -1
        self.mem.write(0, Trit(-1))
        self.mem.write(1, Trit(-1))
        self.mem.write_int(10, 10, 4)
        self.mem.write_int(14, 10, 4)
        prog = [(OP_DOT_PROD, 0, 10, 2), (OP_HALT,)]
        self.cpu.load_program(prog)
        self.cpu.run()
        self.assertEqual(self.cpu.acc.value, -1)

    def test_dot_prod_zero_sum(self):
        # weights = [+1, -1], inputs = [7, 7] -> 0 -> sign = 0
        self.mem.write(0, Trit(1))
        self.mem.write(1, Trit(-1))
        self.mem.write_int(10, 7, 4)
        self.mem.write_int(14, 7, 4)
        prog = [(OP_DOT_PROD, 0, 10, 2), (OP_HALT,)]
        self.cpu.load_program(prog)
        self.cpu.run()
        self.assertEqual(self.cpu.acc.value, 0)

    def test_dot_prod_via_assembler(self):
        program = assemble("DOT_PROD 0, 10, 2\nHALT")
        self.assertEqual(program, [(OP_DOT_PROD, 0, 10, 2), (OP_HALT,)])
