import unittest
from src.ternary.trit import Trit
from src.ternary.memory import Memory
from src.ternary.core import Core, OP_HALT, OP_LOAD, OP_STORE, OP_ADD


class TestCore(unittest.TestCase):
    def setUp(self):
        self.mem = Memory(10)
        self.cpu = Core(self.mem)

    def test_load_and_run_halt(self):
        # Программа: LOAD 5, HALT
        # Адрес 5 содержит значение +1
        self.mem.write(5, Trit(1))
        program = [(OP_LOAD, 5), (OP_HALT,)]
        self.cpu.load_program(program)
        self.cpu.run()
        self.assertEqual(self.cpu.acc, Trit(1))

    def test_store_instruction(self):
        # Программа: LOAD 5, STORE 6, HALT
        self.mem.write(5, Trit(-1))
        program = [(OP_LOAD, 5), (OP_STORE, 6), (OP_HALT,)]
        self.cpu.load_program(program)
        self.cpu.run()
        self.assertEqual(self.mem.read(6), Trit(-1))

    def test_add_instruction(self):
        # Программа: LOAD 5, ADD 6, HALT
        # Память: addr5=+1, addr6=+1 → ACC должен стать -1 с переносом (но мы игнорируем перенос в этой версии)
        self.mem.write(5, Trit(1))
        self.mem.write(6, Trit(1))
        program = [(OP_LOAD, 5), (OP_ADD, 6), (OP_HALT,)]
        self.cpu.load_program(program)
        self.cpu.run()
        # 1 + 1 = -1 (с переносом, но здесь без него)
        self.assertEqual(self.cpu.acc, Trit(-1))

    def test_full_program_sum_two_numbers(self):
        # Сложить два числа из памяти: addr5=+1, addr6=-1 → результат 0
        self.mem.write(5, Trit(1))
        self.mem.write(6, Trit(-1))
        program = [
            (OP_LOAD, 5),   # ACC = +1
            (OP_ADD, 6),    # ACC = +1 + (-1) = 0
            (OP_STORE, 7),  # mem[7] = 0
            (OP_HALT,),
        ]
        self.cpu.load_program(program)
        self.cpu.run()
        self.assertEqual(self.mem.read(7), Trit(0))

    def test_step_returns_false_after_halt(self):
        program = [(OP_HALT,)]
        self.cpu.load_program(program)
        self.cpu._running = True
        result = self.cpu.step()
        self.assertFalse(result)

    def test_unknown_opcode_raises(self):
        # Тестируем неизвестную операцию
        program = [("UNKNOWN", 5)]
        self.cpu.load_program(program)
        self.cpu._running = True
        with self.assertRaises(ValueError):
            self.cpu.step()


if __name__ == "__main__":
    unittest.main()
