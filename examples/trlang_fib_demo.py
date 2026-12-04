#!/usr/bin/env python3
"""Демо: числа Фибоначчи на TRLang (word-арифметика, цикл for)."""
import sys
sys.path.insert(0, '.')

from src.ternary.memory import Memory
from src.ternary.core import Core
from src.compiler.codegen import compile_to_asm

SOURCE = """
var a : word = 0;
var b : word = 1;
var t : word = 0;

for i := 2 to 9 do {
    t := a + b;
    a := b;
    b := t;
}
"""

def main():
    print("=== TRLang: Фибоначчи (fib(9) = 34) ===\n")
    instructions, var_map = compile_to_asm(SOURCE)
    print(f"Инструкций сгенерировано: {len(instructions)}")
    mem = Memory(64)
    cpu = Core(mem)
    cpu.load_program(instructions)
    cpu.run()
    fib9 = mem.read_int(var_map['b'], 4)
    print(f"fib(9) = {fib9}")
    assert fib9 == 34, f"Ожидали 34, получили {fib9}"
    print("✓ Word-арифметика в цикле работает!")
    print("  Примечание: диапазон слова ±40, поэтому fib(10)=55 уже не влезает.")

if __name__ == "__main__":
    main()
