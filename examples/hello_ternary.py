"""Простейший пример: сложение двух тритовых чисел."""
import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.ternary import Trit, TernaryALU

a = [Trit(1), Trit(1)]   # "+ +" = 4 в троичной
b = [Trit(0), Trit(1)]   # "0 +" = 1
result = TernaryALU.sum_vector(a, b)

print("A =", "".join(t.symbol() for t in a))
print("B =", "".join(t.symbol() for t in b))
print("A+B =", "".join(t.symbol() for t in result))
