#!/usr/bin/env python3
"""Демо: классификация 3D-куба troичным перцептроном + верификация на эмуляторе."""
import sys
sys.path.insert(0, '.')

from src.neural.perceptron import (
    cube3d_dataset, search_cube_solution, forward_3d, run_cube_on_emulator
)


def main():
    print("=== Троичный перцептрон: классификация 3D-куба ===\n")
    data = cube3d_dataset()
    print("Датасет (8 вершин куба {-1,+1}³):")
    for (x, y, z), label in data:
        print(f"  ({x:+d},{y:+d},{z:+d}) -> {label:+d}")

    print("\nПоиск решения...")
    sol = search_cube_solution()
    if sol is None:
        print("⚠ Решение не найдено.")
        return
    
    hidden = sol["hidden"]
    output = sol["output"]
    print(f"\nНайдено решение:")
    print(f"  Скрытые нейроны: {len(hidden)}")
    for i, w in enumerate(hidden):
        print(f"    H{i+1} = {w}")
    print(f"  Выходной вес: {output}")

    print("\nВерификация модели (forward_3d):")
    sym = {1: "+", -1: "-", 0: "0"}
    model_ok = True
    for (x, y, z), label in data:
        pred = forward_3d(x, y, z, hidden, output)
        status = "✓" if pred == label else "✗"
        if pred != label:
            model_ok = False
        print(f"  ({x:+d},{y:+d},{z:+d}) ожидали {sym[label]}, модель дала {sym[pred]} {status}")

    print("\nВерификация на эмуляторе (настоящие инструкции DOT_PROD):")
    emu_results = run_cube_on_emulator(hidden, output)
    emu_ok = True
    for (x, y, z), expected, got in emu_results:
        exp_sym = sym[expected]
        status = "✓" if exp_sym == got else "✗"
        if exp_sym != got:
            emu_ok = False
        print(f"  ({x:+d},{y:+d},{z:+d}) ожидали {exp_sym}, эмулятор дал {got} {status}")

    print()
    if model_ok and emu_ok:
        print("✓ Куб решён на троичной архитектуре!")
        print(f"  Модель и эмулятор согласованы на всех 8 точках.")
        print(f"  Минимальная ёмкость: 6 скрытых нейронов (empirically determined).")
    elif model_ok and not emu_ok:
        print("✗ Расхождение между моделью и эмулятором.")
    else:
        print("✗ Модель ошибается — проверить веса.")


if __name__ == "__main__":
    main()
