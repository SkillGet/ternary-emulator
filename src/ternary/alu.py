"""Троичное арифметико-логическое устройство."""
from .trit import Trit


class TernaryALU:
    """Набор базовых троичных операций.

    - min / max  : троичные И / ИЛИ (consensus / quensus)
    - any        : троичное ИЛИ без переноса
    - sum        : сложение тритовых векторов
    """

    @staticmethod
    def min(a: Trit, b: Trit) -> Trit:
        return Trit(min(a.value, b.value))

    @staticmethod
    def max(a: Trit, b: Trit) -> Trit:
        return Trit(max(a.value, b.value))

    @staticmethod
    def any(a: Trit, b: Trit) -> Trit:
        """Квинтенс (quensus): 0 только если оба аргумента противоположны."""
        s = a.value + b.value
        if s == 0 and a.value != 0:
            return Trit(0)
        if a.value == 0:
            return Trit(b.value)
        if b.value == 0:
            return Trit(a.value)
        return Trit(1 if s > 0 else -1)

    @staticmethod
    def sum_vector(a: list, b: list) -> list:
        """Поразрядное сложение двух тритовых векторов одинаковой длины."""
        if len(a) != len(b):
            raise ValueError("Vectors must have equal length")
        result = []
        carry = Trit(0)
        for x, y in zip(reversed(a), reversed(b)):
            s, c1 = x.add(y)
            s2, c2 = s.add(carry)
            result.append(s2)
            carry = Trit(c1.value + c2.value)
            if carry.value not in Trit.VALID:
                carry = Trit(-1 if carry.value < 0 else 1)
        if carry.value != 0:
            result.append(carry)
        result.reverse()
        return result
