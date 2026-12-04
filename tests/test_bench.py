"""Тесты бенчмарк-модуля."""
import unittest
from src.bench import measure, density_table
from src.compiler.codegen import compile_to_asm
from src.ternary.assembler import assemble


class TestBench(unittest.TestCase):
    def test_measure_fib(self):
        instr, vm = compile_to_asm("""
            var a : word = 0;
            var b : word = 1;
            var t : word = 0;
            for i := 2 to 9 do {
                t := a + b;
                a := b;
                b := t;
            }
        """)
        m = measure(instr)
        self.assertGreater(m["steps"], 0)
        self.assertEqual(m["static"], len(instr))
        self.assertEqual(m["mem"].read_int(vm["b"], 4), 34)

    def test_density_table(self):
        rows = density_table(4)
        self.assertEqual(rows[0], (1, 3, 2))
        self.assertEqual(rows[3], (4, 81, 7))


if __name__ == "__main__":
    unittest.main()
