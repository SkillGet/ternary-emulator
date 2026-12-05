#!/usr/bin/env python3
"""Демо: поиск троичных весов XOR-перцептрона + инференс на эмуляторе."""
import sys
sys.path.insert(0, '.')

from src.neural.perceptron import (
    xor_dataset, forward, search_weights, run_on_emulator, TRITS
)


def main():
    print("=== Троичный перцептрон XOR ===\n")
    data = xor_dataset()
    print("Датасет (кодировка {-1,+1}):")
    for (x1, x2), y in data:
        print(f"  ({x1:+d}, {x2:+d}) -> {y:+d}")

    print("\nПоиск весов среди тритовых комбинаций...")
    solutions = search_weights(data)
    print(f"Найдено решений: {len(solutions)}")

    if not solutions:
        print("⚠ Ни одно решение не проходит весь датасет.")
        print("Это содержательный научный результат: узкая сеть "
              "(3-3-3) с тритовыми весами не представляет XOR.")
        return

    w1, w2, w3 = solutions[0]
    print(f"\nПервое решение:")
    print(f"  W1 = {w1}")
    print(f"  W2 = {w2}")
    print(f"  W3 = {w3}")

    print("\nВерификация на эмуляторе (настоящие инструкции DOT_PROD):")
    results = run_on_emulator(w1, w2, w3, data)
    ok = True
    symbol_map = {1: "+", -1: "-", 0: "0"}
    for (x1, x2), expected, got in results:
        exp_sym = symbol_map[expected]
        status = "✓" if exp_sym == got else "✗"
        if exp_sym != got:
            ok = False
        print(f"  ({x1:+d},{x2:+d}) ожидали {exp_sym}, "
              f"эмулятор дал {got} {status}")

    if ok:
        print("\n✓ XOR решён на троичной архитектуре!")
        print(f"  Всего решений найдено: {len(solutions)}")
    else:
        print("\n✗ Расхождение между model-level и emulator-level")


if __name__ == "__main__":
    main()
