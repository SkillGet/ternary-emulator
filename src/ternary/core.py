"""Троичное процессорное ядро.

Архитектура: программа — список инструкций (op, addr), данные — в Memory.
Инструкции хранятся отдельно от тритовой памяти, чтобы не нарушать
диапазон трита {-1, 0, +1}.

Регистры:
- PC (program counter): индекс текущей инструкции в программе
- ACC (accumulator): аккумулятор (трит)
- FLAG: флаг сравнения (трит: -1 меньше, 0 равно, +1 больше)
"""

from .trit import Trit
from .memory import Memory

# Коды операций (обычные int, НЕ триты)
OP_HALT = "HALT"
OP_LOAD = "LOAD"
OP_STORE = "STORE"
OP_ADD = "ADD"
OP_SUB = "SUB"
OP_CMP = "CMP"
OP_JUMP = "JUMP"
OP_JZ = "JZ"
OP_JNZ = "JNZ"
OP_JPOS = "JPOS"    # Jump if flag > 0 (ACC > mem)
OP_JNEG = "JNEG"    # Jump if flag < 0 (ACC < mem)
OP_NOP = "NOP"
OP_LOAD_CONST = "LOAD_CONST"
OP_ADD_TEMP = "ADD_TEMP"
OP_SUB_TEMP = "SUB_TEMP"
OP_CMP_TEMP = "CMP_TEMP"
OP_LOAD_CONST_ZERO = "LOAD_CONST_ZERO"
OP_LOAD_CONST_ONE = "LOAD_CONST_ONE"
OP_LOAD_CONST_NEG = "LOAD_CONST_NEG"
OP_LOADI = "LOADI"
OP_STOREI = "STOREI"
OP_LOADW_CONST = "LOADW_CONST"
OP_ADDW = "ADDW"
OP_CMPW = "CMPW"
OP_SEXTW = "SEXTW"
OP_MIN = "MIN"
OP_MAX = "MAX"
OP_CONS = "CONS"
OP_OUT = "OUT"
OP_DOT_PROD = "DOT_PROD"


class Core:
    """Минимальное троичное процессорное ядро."""

    def __init__(self, memory: Memory) -> None:
        self._memory = memory
        self._pc = 0
        self._acc = Trit(0)
        self._flag = Trit(0)
        self._running = False
        self._program = []
        self._output = []

    @property
    def pc(self) -> int:
        return self._pc

    @property
    def acc(self) -> Trit:
        return self._acc

    @property
    def flag(self) -> Trit:
        return self._flag

    @property
    def output(self) -> list:
        """Буфер символов, записанных инструкцией OUT."""
        return self._output

    @property
    def memory(self):
        """Публичный доступ к памяти (для отладчика)."""
        return self._memory

    def load_program(self, program: list) -> None:
        """Загрузить программу.

        program: список инструкций, каждая — tuple:
            ("HALT",) / ("NOP",)
            ("LOAD", addr) / ("STORE", addr)
            ("ADD", addr) / ("SUB", addr) / ("CMP", addr)
            ("JUMP", addr) / ("JZ", addr) / ("JNZ", addr)
            ("JPOS", addr) / ("JNEG", addr)
        """
        self._program = list(program)
        self._output = []
        self._pc = 0
        self._acc = Trit(0)
        self._flag = Trit(0)

    def _jump(self, target: int) -> None:
        """Безопасный переход: цель в пределах [0, len(program)]."""
        if target < 0 or target > len(self._program):
            raise ValueError(f"Invalid jump target: {target}")
        self._pc = target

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
            self._acc = self._memory.read(instr[1])
        elif op == OP_STORE:
            self._memory.write(instr[1], self._acc)
        elif op == OP_ADD:
            mem_val = self._memory.read(instr[1])
            self._acc, _carry = self._acc.add(mem_val)
        elif op == OP_SUB:
            mem_val = self._memory.read(instr[1])
            self._acc, _carry = self._acc.add(mem_val.negate())
        elif op == OP_CMP:
            mem_val = self._memory.read(instr[1])
            diff = self._acc.value - mem_val.value
            self._flag = Trit(-1 if diff < 0 else (1 if diff > 0 else 0))
        elif op == OP_JUMP:
            self._jump(instr[1])
        elif op == OP_JZ:
            if self._flag.value == 0:
                self._jump(instr[1])
        elif op == OP_JNZ:
            if self._flag.value != 0:
                self._jump(instr[1])
        elif op == OP_JPOS:
            if self._flag.value > 0:
                self._jump(instr[1])
        elif op == OP_JNEG:
            if self._flag.value < 0:
                self._jump(instr[1])
        elif op == OP_NOP:
            pass
        elif op == OP_LOAD_CONST:
            val = instr[1]
            # Конвертируем целое число в трит (для одиночных значений)
            if val == 0:
                self._acc = Trit(0)
            elif val > 0:
                self._acc = Trit(1)
            else:
                self._acc = Trit(-1)
        elif op == OP_ADD_TEMP:
            # TODO: реализовать стек значений для полноценной арифметики
            pass
        elif op == OP_SUB_TEMP:
            pass
        elif op == OP_CMP_TEMP:
            pass
        elif op == OP_LOADI:
            slot_addr = instr[1]
            # Читаем абсолютный адрес из слота как многобитное слово (3 трита = диапазон ±13)
            abs_addr = self._memory.read_int(slot_addr, 4)
            self._acc = self._memory.read(abs_addr)
        elif op == OP_STOREI:
            slot_addr = instr[1]
            abs_addr = self._memory.read_int(slot_addr, 4)
            self._memory.write(abs_addr, self._acc)
        elif op == OP_LOADW_CONST:
            slot, value = instr[1], instr[2]
            if not -40 <= value <= 40:
                raise ValueError(f"Word constant out of range [-40, 40]: {value}")
            self._memory.write_int(slot, value, 4)
        elif op == OP_ADDW:
            dst, src = instr[1], instr[2]
            a = self._memory.read_int(dst, 4)
            b = self._memory.read_int(src, 4)
            self._memory.write_int(dst, a + b, 4)
        elif op == OP_CMPW:
            a = self._memory.read_int(instr[1], 4)
            b = self._memory.read_int(instr[2], 4)
            diff = a - b
            self._flag = Trit(-1 if diff < 0 else (1 if diff > 0 else 0))
        elif op == OP_SEXTW:
            dst, src = instr[1], instr[2]
            self._memory.write_int(dst, self._memory.read(src).value, 4)
        elif op == OP_MIN:
            m = self._memory.read(instr[1])
            self._acc = Trit(min(self._acc.value, m.value))
        elif op == OP_MAX:
            m = self._memory.read(instr[1])
            self._acc = Trit(max(self._acc.value, m.value))
        elif op == OP_CONS:
            m = self._memory.read(instr[1])
            a = self._acc.value
            b = m.value
            self._acc = Trit(a if a == b else 0)
        elif op == OP_OUT:
            self._output.append(self._acc.symbol())
        elif op == OP_DOT_PROD:
            # DOT_PROD w_addr, v_addr, n
            # ACC = sign(sum(w[i] * v[i])) — троичный выход активации
            w_addr, v_addr, n = instr[1], instr[2], instr[3]
            total = 0
            for i in range(n):
                w = self._memory.read(w_addr + i).value   # трит {-1, 0, +1}
                v = self._memory.read_int(v_addr + i * 4, 4)  # слово по 4 трита
                total += w * v
            # Активация sign(): результат всегда трит
            self._acc = Trit(1 if total > 0 else (-1 if total < 0 else 0))
        elif op == OP_LOAD_CONST_ZERO:
            self._acc = Trit(0)
        elif op == OP_LOAD_CONST_ONE:
            self._acc = Trit(1)
        elif op == OP_LOAD_CONST_NEG:
            self._acc = Trit(-1)
        else:
            raise ValueError(f"Unknown opcode: {op}")

        return True

    def run(self) -> None:
        """Выполнить программу до HALT или конца."""
        self._running = True
        while self._running:
            if not self.step():
                break
