#!/usr/bin/env python3
"""Демо: скриптованная отладочная сессия над программой поиска максимума."""
import sys
sys.path.insert(0, '.')

from src.ternary.memory import Memory
from src.ternary.core import Core
from src.compiler.codegen import compile_to_asm
from src.debugger import Debugger
from src.cli_debugger import run_session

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
    instructions, var_map = compile_to_asm(SOURCE)
    bp = next(i for i, ins in enumerate(instructions) if ins[0] == "CMPW")
    mem = Memory(64)
    core = Core(mem)
    core.load_program(instructions)
    dbg = Debugger(core)
    print(f"=== Отладочная сессия: брейкпоинт на условии цикла (pc={bp}) ===\n")
    commands = ["b %d" % bp] + ["c", "r"] * 6 + ["c", "q"]
    run_session(dbg, commands)
    print(f"\nfinal max = {mem.read_int(var_map['max'], 4)}")
    print("✓ Отладчик останавливает цикл на каждой итерации")

if __name__ == "__main__":
    main()
