"""Тесты расширенного набора команд (stage9)."""
import unittest
from src.ternary.trit import Trit
from src.ternary.memory import Memory
from src.ternary.core import (
    Core, OP_HALT, OP_LOAD, OP_STORE, OP_ADD,
    OP_SUB, OP_CMP, OP_JUMP, OP_JZ, OP_JNZ,
    OP_JPOS, OP_JNEG, OP_NOP, OP_LOADI, OP_STOREI,
    OP_LOAD_CONST_ZERO, OP_LOAD_CONST_ONE, OP_LOAD_CONST_NEG,
)
from src.ternary.assembler import assemble


class TestSubInstruction(unittest.TestCase):
    def setUp(self):
        self.mem = Memory(10)
        self.cpu = Core(self.mem)

    def test_sub_no_borrow(self):
        # 1 - 0 = 1
        self.mem.write(5, Trit(1))
        self.mem.write(6, Trit(0))
        self.cpu.load_program([(OP_LOAD, 5), (OP_SUB, 6), (OP_HALT,)])
        self.cpu.run()
        self.assertEqual(self.cpu.acc, Trit(1))

    def test_sub_with_borrow(self):
        # 0 - 1 = -1
        self.mem.write(5, Trit(0))
        self.mem.write(6, Trit(1))
        self.cpu.load_program([(OP_LOAD, 5), (OP_SUB, 6), (OP_HALT,)])
        self.cpu.run()
        self.assertEqual(self.cpu.acc, Trit(-1))

    def test_sub_self_is_zero(self):
        # x - x = 0
        self.mem.write(5, Trit(-1))
        self.cpu.load_program([(OP_LOAD, 5), (OP_SUB, 5), (OP_HALT,)])
        self.cpu.run()
        self.assertEqual(self.cpu.acc, Trit(0))

    def test_sub_overflow_wraps(self):
        # -1 - 1 = -2 -> цифра 1, перенос -1 отбрасывается
        self.mem.write(5, Trit(-1))
        self.mem.write(6, Trit(1))
        self.cpu.load_program([(OP_LOAD, 5), (OP_SUB, 6), (OP_HALT,)])
        self.cpu.run()
        self.assertEqual(self.cpu.acc, Trit(1))


class TestCmpInstruction(unittest.TestCase):
    def setUp(self):
        self.mem = Memory(10)
        self.cpu = Core(self.mem)

    def _cmp(self, acc_val, mem_val):
        self.mem.write(5, Trit(acc_val))
        self.mem.write(6, Trit(mem_val))
        self.cpu.load_program([(OP_LOAD, 5), (OP_CMP, 6), (OP_HALT,)])
        self.cpu.run()
        return self.cpu.flag

    def test_cmp_equal(self):
        self.assertEqual(self._cmp(1, 1), Trit(0))

    def test_cmp_greater(self):
        self.assertEqual(self._cmp(1, -1), Trit(1))

    def test_cmp_less(self):
        self.assertEqual(self._cmp(-1, 1), Trit(-1))

    def test_cmp_zero_vs_minus(self):
        self.assertEqual(self._cmp(0, -1), Trit(1))


class TestJumps(unittest.TestCase):
    def setUp(self):
        self.mem = Memory(10)
        self.cpu = Core(self.mem)

    def test_jump_unconditional(self):
        # 0: JUMP 2 пропускает индекс 1
        self.mem.write(5, Trit(1))
        self.mem.write(6, Trit(-1))
        prog = [(OP_JUMP, 2), (OP_LOAD, 5), (OP_LOAD, 6), (OP_HALT,)]
        self.cpu.load_program(prog)
        self.cpu.run()
        self.assertEqual(self.cpu.acc, Trit(-1))

    def test_jz_taken_when_flag_zero(self):
        # Флаг сброшен при загрузке -> JZ срабатывает
        self.mem.write(5, Trit(1))
        self.mem.write(6, Trit(-1))
        prog = [(OP_JZ, 2), (OP_LOAD, 5), (OP_LOAD, 6), (OP_HALT,)]
        self.cpu.load_program(prog)
        self.cpu.run()
        self.assertEqual(self.cpu.acc, Trit(-1))

    def test_jz_not_taken_when_flag_set(self):
        self.mem.write(5, Trit(1))
        self.mem.write(6, Trit(-1))
        prog = [
            (OP_LOAD, 5), (OP_CMP, 6),  # flag = +1
            (OP_JZ, 5),                 # не срабатывает
            (OP_LOAD, 6), (OP_HALT,),
        ]
        self.cpu.load_program(prog)
        self.cpu.run()
        self.assertEqual(self.cpu.acc, Trit(-1))

    def test_jnz_taken_when_flag_set(self):
        self.mem.write(5, Trit(1))
        self.mem.write(6, Trit(-1))
        prog = [
            (OP_LOAD, 5), (OP_CMP, 6),  # flag = +1
            (OP_JNZ, 4),                # прыжок на индекс 4
            (OP_LOAD, 5),               # пропущено
            (OP_LOAD, 6), (OP_HALT,),
        ]
        self.cpu.load_program(prog)
        self.cpu.run()
        self.assertEqual(self.cpu.acc, Trit(-1))

    def test_jump_invalid_target_raises(self):
        self.cpu.load_program([(OP_JUMP, 99), (OP_HALT,)])
        with self.assertRaises(ValueError):
            self.cpu.run()

    def test_jump_negative_target_raises(self):
        self.cpu.load_program([(OP_JUMP, -1), (OP_HALT,)])
        with self.assertRaises(ValueError):
            self.cpu.run()


class TestNop(unittest.TestCase):
    def setUp(self):
        self.mem = Memory(10)
        self.cpu = Core(self.mem)

    def test_nop_does_nothing(self):
        self.mem.write(5, Trit(1))
        prog = [(OP_NOP,), (OP_LOAD, 5), (OP_NOP,), (OP_HALT,)]
        self.cpu.load_program(prog)
        self.cpu.run()
        self.assertEqual(self.cpu.acc, Trit(1))
        self.assertEqual(self.cpu.pc, 4)


class TestAssemblerExt(unittest.TestCase):
    def test_new_mnemonics(self):
        source = "SUB 1\nCMP 2\nJUMP 3\nJZ 4\nJNZ 5\nNOP\nHALT"
        program = assemble(source)
        self.assertEqual(program, [
            (OP_SUB, 1), (OP_CMP, 2), (OP_JUMP, 3),
            (OP_JZ, 4), (OP_JNZ, 5), (OP_NOP,), (OP_HALT,),
        ])

    def test_nop_without_address(self):
        self.assertEqual(assemble("NOP"), [(OP_NOP,)])

    def test_jump_requires_address(self):
        with self.assertRaises(ValueError):
            assemble("JUMP")


if __name__ == "__main__":
    unittest.main()


class TestConditionalJumps(unittest.TestCase):
    """Тесты JPOS и JNEG."""

    def setUp(self):
        self.mem = Memory(10)
        self.cpu = Core(self.mem)

    def test_jpos_taken_when_flag_positive(self):
        # ACC=1, mem=−1 → flag=+1 → JPOS срабатывает
        self.mem.write(5, Trit(1))
        self.mem.write(6, Trit(-1))
        prog = [
            (OP_LOAD, 5), (OP_CMP, 6),  # flag = +1
            (OP_JPOS, 4),               # прыжок на индекс 4
            (OP_LOAD, 5),               # пропущено
            (OP_LOAD, 6), (OP_HALT,),
        ]
        self.cpu.load_program(prog)
        self.cpu.run()
        self.assertEqual(self.cpu.acc, Trit(-1))  # загружено из индекса 4

    def test_jpos_not_taken_when_flag_negative(self):
        # ACC=−1, mem=1 → flag=−1 → JPOS не срабатывает
        self.mem.write(5, Trit(-1))
        self.mem.write(6, Trit(1))
        prog = [
            (OP_LOAD, 5), (OP_CMP, 6),  # flag = −1
            (OP_JPOS, 4),               # не срабатывает
            (OP_LOAD, 6), (OP_HALT,),
        ]
        self.cpu.load_program(prog)
        self.cpu.run()
        self.assertEqual(self.cpu.acc, Trit(1))  # загружено из индекса 2

    def test_jneg_taken_when_flag_negative(self):
        # ACC=−1, mem=1 → flag=−1 → JNEG срабатывает
        self.mem.write(5, Trit(-1))
        self.mem.write(6, Trit(1))
        prog = [
            (OP_LOAD, 5), (OP_CMP, 6),  # flag = −1
            (OP_JNEG, 4),               # прыжок на индекс 4
            (OP_LOAD, 5),               # пропущено
            (OP_LOAD, 6), (OP_HALT,),
        ]
        self.cpu.load_program(prog)
        self.cpu.run()
        self.assertEqual(self.cpu.acc, Trit(1))  # загружено из индекса 4

    def test_jneg_not_taken_when_flag_positive(self):
        # ACC=1, mem=−1 → flag=+1 → JNEG не срабатывает
        self.mem.write(5, Trit(1))
        self.mem.write(6, Trit(-1))
        prog = [
            (OP_LOAD, 5), (OP_CMP, 6),  # flag = +1
            (OP_JNEG, 4),               # не срабатывает
            (OP_LOAD, 6), (OP_HALT,),
        ]
        self.cpu.load_program(prog)
        self.cpu.run()
        self.assertEqual(self.cpu.acc, Trit(-1))  # загружено из индекса 2


class TestIndirectAccess(unittest.TestCase):
    """Тесты инструкций LOADI и STOREI."""

    def setUp(self):
        self.mem = Memory(30)
        self.cpu = Core(self.mem)

    def test_loadi_reads_from_computed_address(self):
        # Слот 25 хранит абсолютный адрес 10 (в 3 тритах)
        self.mem.write_int(25, 10, 4)
        # В mem[10] лежит значение +1
        self.mem.write(10, Trit(1))
        prog = [(OP_LOADI, 25), (OP_HALT,)]
        self.cpu.load_program(prog)
        self.cpu.run()
        self.assertEqual(self.cpu.acc, Trit(1))

    def test_storei_writes_to_computed_address(self):
        # Слот 25 хранит абсолютный адрес 12
        self.mem.write_int(25, 12, 4)
        # Грузим +1 в ACC и сохраняем по адресу из слота
        prog = [
            (OP_LOAD_CONST_ONE,),
            (OP_STOREI, 25),
            (OP_HALT,),
        ]
        self.cpu.load_program(prog)
        self.cpu.run()
        self.assertEqual(self.mem.read(12), Trit(1))

    def test_indirect_then_direct_roundtrip(self):
        """Полный цикл indirect access: слот адреса → LOADI."""
        # arr база = 20, индекс i = 2 → адрес = 22
        self.mem.write(22, Trit(-1))   # arr[2] = -1
        self.mem.write_int(3, 22, 4)   # слот адреса 3 содержит 22
        prog = [(OP_LOADI, 3), (OP_HALT,)]
        self.cpu.load_program(prog)
        self.cpu.run()
        self.assertEqual(self.cpu.acc, Trit(-1))

if __name__ == "__main__":
    unittest.main()
