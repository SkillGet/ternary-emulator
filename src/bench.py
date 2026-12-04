"""Бенчмарк-метрики троичных программ.

Измеряет:
- static: число инструкций в скомпилированной программе;
- steps: динамическое число выполненных шагов;
- output: буфер вывода программы;
- mem/core: объекты для чтения результатов.

Плюс таблица плотности представления: сколько состояний даёт
n тритов и сколько бит нужно двоичной машине для того же числа.
"""
import math

from .debugger import Debugger
from .ternary.memory import Memory
from .ternary.core import Core


def measure(instructions, mem_size=64) -> dict:
    """Выполнить программу и собрать метрики."""
    mem = Memory(mem_size)
    core = Core(mem)
    core.load_program(instructions)
    dbg = Debugger(core)
    dbg.run()
    return {
        "static": len(instructions),
        "steps": dbg.steps,
        "output": list(core.output),
        "mem": mem,
        "core": core,
    }


def density_table(n_max=6) -> list:
    """Строки (триты, состояния, эквивалентные биты)."""
    rows = []
    for n in range(1, n_max + 1):
        states = 3 ** n
        bits = math.ceil(math.log2(states))
        rows.append((n, states, bits))
    return rows
