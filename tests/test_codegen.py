"""Интеграционные тесты компилятора TRLang -> Core."""
import unittest
from src.ternary.memory import Memory
from src.ternary.core import Core
from src.compiler.codegen import compile_to_asm


def run_program(source, mem_size=64):
    instructions, var_map = compile_to_asm(source)
    mem = Memory(mem_size)
    cpu = Core(mem)
    cpu.load_program(instructions)
    cpu.run()
    return mem, cpu, var_map


class TestCodegen(unittest.TestCase):
    def test_sum_array(self):
        src = """
        var arr[5] : trit;
        arr[0] := -1;
        arr[1] := 0;
        arr[2] := 1;
        arr[3] := -1;
        arr[4] := 1;
        var sum : word = 0;
        for i := 0 to 4 do {
            sum := sum + arr[i];
        }
        """
        mem, cpu, vm = run_program(src)
        self.assertEqual(mem.read_int(vm['sum'], 4), 0)

    def test_for_loop_counter_sum(self):
        src = """
        var sum : word = 0;
        for i := 0 to 4 do {
            sum := sum + i;
        }
        """
        mem, cpu, vm = run_program(src)
        self.assertEqual(mem.read_int(vm['sum'], 4), 10)

    def test_if_else(self):
        src = """
        var x : word = 3;
        var y : word = 5;
        var m : word = 0;
        if (x < y) {
            m := x;
        } else {
            m := y;
        }
        """
        mem, cpu, vm = run_program(src)
        self.assertEqual(mem.read_int(vm['m'], 4), 3)


if __name__ == "__main__":
    unittest.main()


class TestComparisons(unittest.TestCase):
    """Все шесть операторов сравнения в условиях if."""

    def _run_cond(self, op, x=3, y=5):
        src = f"""
        var x : word = {x};
        var y : word = {y};
        var r : word = 0;
        if (x {op} y) {{
            r := 1;
        }}
        """
        mem, cpu, vm = run_program(src)
        return mem.read_int(vm['r'], 4)

    def test_lt_true(self):
        self.assertEqual(self._run_cond('<'), 1)

    def test_lt_false(self):
        self.assertEqual(self._run_cond('<', 5, 3), 0)

    def test_gt_true(self):
        self.assertEqual(self._run_cond('>', 5, 3), 1)

    def test_gt_false(self):
        self.assertEqual(self._run_cond('>', 3, 5), 0)

    def test_eq_true(self):
        self.assertEqual(self._run_cond('==', 4, 4), 1)

    def test_eq_false(self):
        self.assertEqual(self._run_cond('==', 4, 5), 0)

    def test_ne_true(self):
        self.assertEqual(self._run_cond('!=', 4, 5), 1)

    def test_ne_false(self):
        self.assertEqual(self._run_cond('!=', 4, 4), 0)

    def test_le_true(self):
        self.assertEqual(self._run_cond('<=', 4, 4), 1)

    def test_le_false(self):
        self.assertEqual(self._run_cond('<=', 5, 4), 0)

    def test_ge_true(self):
        self.assertEqual(self._run_cond('>=', 4, 4), 1)

    def test_ge_false(self):
        self.assertEqual(self._run_cond('>=', 3, 4), 0)

    def test_fibonacci(self):
        src = """
        var a : word = 0;
        var b : word = 1;
        var t : word = 0;
        for i := 2 to 9 do {
            t := a + b;
            a := b;
            b := t;
        }
        """
        mem, cpu, vm = run_program(src)
        self.assertEqual(mem.read_int(vm['b'], 4), 34)
