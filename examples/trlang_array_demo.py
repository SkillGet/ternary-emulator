#!/usr/bin/env python3
"""Демо: сумма массива тритов через цикл for с динамической индексацией."""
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
arr[4] := 1;

var sum : word = 0;

for i := 0 to 4 do {
    sum := sum + arr[i];
}
"""

def main():
    print("=== TRLang: сумма массива через for с arr[i] ===\n")
    print(SOURCE)
    instructions, var_map = compile_to_asm(SOURCE)
    print(f"Инструкций сгенерировано: {len(instructions)}")
    mem = Memory(64)
    cpu = Core(mem)
    cpu.load_program(instructions)
    cpu.run()
    arr = [mem.read(var_map[f'arr[{i}]']).symbol() for i in range(5)]
    total = mem.read_int(var_map['sum'], 4)
    print(f"Массив: {arr}")
    print(f"sum = {total}")
    assert total == 0, f"Ожидали 0, получили {total}"
    print("✓ Динамическая индексация arr[i] работает!")

if __name__ == "__main__":
    main()
