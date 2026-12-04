#!/usr/bin/env python3
"""Демо: поиск максимума в массиве — условие + цикл + динамическая индексация."""
import sys
sys.path.insert(0, '.')

from src.ternary.memory import Memory
from src.ternary.core import Core
from src.compiler.codegen import compile_to_asm

SOURCE = """
var arr[5] : trit;
arr[0] := -1;
arr[1] := 0;
arr[2] := 1;
arr[3] := -1;
arr[4] := 0;

var max : word = -1;

for i := 0 to 4 do {
    if (arr[i] > max) {
        max := arr[i];
    }
}
"""

def main():
    print("=== TRLang: поиск максимума (if + for + arr[i]) ===\n")
    instructions, var_map = compile_to_asm(SOURCE)
    print(f"Инструкций сгенерировано: {len(instructions)}")
    mem = Memory(64)
    cpu = Core(mem)
    cpu.load_program(instructions)
    cpu.run()
    arr = [mem.read(var_map[f'arr[{i}]']).symbol() for i in range(5)]
    maximum = mem.read_int(var_map['max'], 4)
    print(f"Массив: {arr}")
    print(f"max = {maximum}")
    assert maximum == 1, f"Ожидали 1, получили {maximum}"
    print("✓ Поиск максимума работает!")

if __name__ == "__main__":
    main()
