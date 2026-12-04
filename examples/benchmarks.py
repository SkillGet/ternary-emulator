#!/usr/bin/env python3
"""Бенчмарки: метрики всех демо-программ + таблица плотности."""
import sys
sys.path.insert(0, '.')

from src.bench import measure, density_table
from src.compiler.codegen import compile_to_asm
from src.ternary.assembler import assemble

SUM_ARRAY = """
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

MAX_SEARCH = """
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

FIB = """
var a : word = 0;
var b : word = 1;
var t : word = 0;
for i := 2 to 9 do {
    t := a + b;
    a := b;
    b := t;
}
"""

MEDIAN_ASM = """
LOAD 0
MIN 1
STORE 10
LOAD 0
MAX 1
STORE 11
LOAD 11
MIN 2
STORE 12
LOAD 10
MAX 12
OUT
HALT
"""


def main():
    print("=== Бенчмарки троичного эмулятора (v0.5) ===\n")
    print(f"{'program':<12}{'static':>8}{'steps':>8}  result")

    instr, vm = compile_to_asm(SUM_ARRAY)
    m = measure(instr)
    print(f"{'sum_array':<12}{m['static']:>8}{m['steps']:>8}  sum={m['mem'].read_int(vm['sum'], 4)}")

    instr, vm = compile_to_asm(MAX_SEARCH)
    m = measure(instr)
    print(f"{'max_search':<12}{m['static']:>8}{m['steps']:>8}  max={m['mem'].read_int(vm['max'], 4)}")

    instr, vm = compile_to_asm(FIB)
    m = measure(instr)
    print(f"{'fib(9)':<12}{m['static']:>8}{m['steps']:>8}  fib={m['mem'].read_int(vm['b'], 4)}")

    m = measure(assemble(MEDIAN_ASM))
    print(f"{'median3':<12}{m['static']:>8}{m['steps']:>8}  out={''.join(m['output'])}")

    print("\nПлотность представления (триты vs биты):")
    print(f"{'триты':>6}{'состояния':>12}{'биты':>8}")
    for n, states, bits in density_table(6):
        print(f"{n:>6}{states:>12}{bits:>8}")
    print("\n4 трита = 81 состояние = 7 бит: экономия ячеек памяти ~43%")


if __name__ == "__main__":
    main()
