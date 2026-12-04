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
