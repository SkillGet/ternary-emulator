"""Базовый тип трита в сбалансированной троичной системе."""
from __future__ import annotations
from typing import Tuple


class Trit:
    """Трит принимает значения из множества {-1, 0, +1}."""

    __slots__ = ("_value",)
    VALID = (-1, 0, 1)

    def __init__(self, value: int) -> None:
        if value not in self.VALID:
            raise ValueError(f"Trit value must be in {self.VALID}, got {value}")
        self._value = value

    @property
    def value(self) -> int:
        return self._value

    def __repr__(self) -> str:
        return f"Trit({self._value:+d})"

    def __eq__(self, other: object) -> bool:
        if isinstance(other, Trit):
            return self._value == other._value
        if isinstance(other, int):
            return self._value == other
        return NotImplemented

    def __hash__(self) -> int:
        return hash(self._value)

    def negate(self) -> "Trit":
        """Троичное отрицание: -x."""
        return Trit(-self._value)

    def add(self, other: "Trit") -> Tuple["Trit", "Trit"]:
        """Сложение двух тритов. Возвращает (сумма, перенос).

        Сбалансированная троичная арифметика:
            -1 + -1 = -2 = -1*3 + 1  -> (1, -1)
             1 +  1 =  2 =  1*3 - 1  -> (-1, 1)
        """
        s = self._value + other._value
        if s < -1:
            return Trit(s + 3), Trit(-1)
        if s > 1:
            return Trit(s - 3), Trit(1)
        return Trit(s), Trit(0)

    SYMBOLS = {-1: "-", 0: "0", 1: "+"}

    def symbol(self) -> str:
        return self.SYMBOLS[self._value]
