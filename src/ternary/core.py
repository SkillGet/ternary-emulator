"""Троичное процессорное ядро.

Архитектура: программа — список инструкций (op, addr), данные — в Memory.
Инструкции хранятся отдельно от тритовой памяти, чтобы не нарушать
диапазон трита {-1, 0, +1}.
"""
from .trit import Trit
from .memory import Memory


# Коды операций (обычные int, НЕ триты)
OP_HALT = "HALT"
OP_LOAD = "LOAD"
OP_STORE = "STORE"
OP_ADD = "ADD"


class Core:
    """Минимальное троичное процессорное ядро.

    Регистры:
    - PC (program counter): индекс текущей инструкции в программе
    - ACC (accumulator): аккумулятор (трит)
    """

    def __init__(self, memory: Memory) -> None:
        self._memory = memory
        self._pc = 0
        self._acc = Trit(0)
        self._running = False
        self._program = []

    @property
    def pc(self) -> int:
        return self._pc

    @property
    def acc(self) -> Trit:
        return self._acc

    def load_program(self, program: list) -> None:
        """Загрузить программу.

        program: список инструкций, каждая — tuple:
            ("HALT",)
            ("LOAD", addr)
            ("STORE", addr)
            ("ADD", addr)
        """
        self._program = list(program)
        self._pc = 0
        self._acc = Trit(0)

    def step(self) -> bool:
        """Выполнить одну инструкцию."""
        if not self._running:
            return False
        if self._pc >= len(self._program):
            self._running = False
            return False

        instr = self._program[self._pc]
        op = instr[0]
        self._pc += 1

        if op == OP_HALT:
            self._running = False
            return False
        elif op == OP_LOAD:
            addr = instr[1]
            self._acc = self._memory.read(addr)
        elif op == OP_STORE:
            addr = instr[1]
            self._memory.write(addr, self._acc)
        elif op == OP_ADD:
            addr = instr[1]
            mem_val = self._memory.read(addr)
            result, _carry = self._acc.add(mem_val)
            self._acc = result
        else:
            raise ValueError(f"Unknown opcode: {op}")

        return True

    def run(self) -> None:
        """Выполнить программу до HALT или конца."""
        self._running = True
        while self._running:
            if not self.step():
                break
