"""Терминальный отладчик для троичного эмулятора.

Оборачивает Core и даёт пошаговое выполнение, брейкпоинты и снимки состояния.
Используется из тестов и (опционально) в CLI-режиме.
"""
from .ternary.core import Core


class Debugger:
    """Отладчик над троичным ядром."""

    def __init__(self, core: Core) -> None:
        self._core = core
        self._breakpoints = set()
        self._trace = []
        self._steps = 0

    @property
    def core(self) -> Core:
        return self._core

    @property
    def steps(self) -> int:
        return self._steps

    @property
    def trace(self) -> list:
        return list(self._trace)

    def set_breakpoint(self, pc: int) -> None:
        """Установить брейкпоинт на индексе инструкции."""
        if pc < 0:
            raise ValueError(f"Invalid breakpoint PC: {pc}")
        self._breakpoints.add(pc)

    def clear_breakpoints(self) -> None:
        self._breakpoints.clear()

    def state(self) -> dict:
        """Снимок состояния: pc, acc, flag, output (последние 10 символов)."""
        return {
            "pc": self._core.pc,
            "acc": self._core.acc.value,
            "flag": self._core.flag.value,
            "output": list(self._core.output),
        }

    def step(self) -> bool:
        """Выполнить одну инструкцию, записать её в trace."""
        before = self.state()
        self._core._running = True
        result = self._core.step()
        self._trace.append((self._steps, before["pc"]))
        self._steps += 1
        return result

    def run(self) -> None:
        """Выполнять программу до HALT или брейкпоинта.

        Если выполнение уже стоит на брейкпоинте, сначала делаем
        один шаг через него, чтобы следующая остановка была новой.
        """
        self._core._running = True
        if self._core.pc in self._breakpoints:
            self.step()
        while self._core._running:
            if self._core.pc in self._breakpoints:
                break
            if not self.step():
                break
