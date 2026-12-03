#!/usr/bin/env python3
"""Демо: первая программа на TRLang → компиляция → выполнение."""

import sys
sys.path.insert(0, '.')

from src.compiler.parser import parse
from src.compiler.codegen import compile_to_asm
from src.ternary.trit import Trit
from src.ternary.memory import Memory
from src.ternary.core import Core


# Программа на TRLang: сумма двух тритов
TRLANG_SOURCE = """
var a : trit = +1;
var b : trit = -1;
var sum : trit;

sum := a + b;
"""


def main():
    print("=== Демо компилятора TRLang ===\n")
    
    # 1. Парсим исходный код
    print("Исходный код TRLang:")
    print(TRLANG_SOURCE)
    
    ast = parse(TRLANG_SOURCE)
    print(f"\n✓ AST построен: {len(ast.declarations)} деклараций, {len(ast.statements)} инструкций\n")
    
    # 2. Компилируем в ассемблер
    instructions, var_map = compile_to_asm(TRLANG_SOURCE)
    
    print("Скомпилированные инструкции:")
    for i, instr in enumerate(instructions):
        print(f"  [{i}] {instr}")
    
    print(f"\nКарта переменных: {var_map}\n")
    
    # 3. Выполняем на эмуляторе
    memory = Memory(40)
    cpu = Core(memory)
    
    # Загружаем программу
    cpu.load_program(instructions)
    
    print("Выполнение программы...")
    cpu.run()
    
    # Читаем результат
    sum_addr = var_map.get('sum', None)
    if sum_addr is not None:
        result = memory.read(sum_addr)
        print(f"\nРезультат: sum = {result.symbol()} ({result.value})")
        
        # Проверка
        expected = Trit(0)  # +1 + (-1) = 0
        if result == expected:
            print("✓ Программа выполнилась корректно!")
        else:
            print(f"✗ Ожидалось {expected.symbol()}, получено {result.symbol()}")
    else:
        print("✗ Переменная 'sum' не найдена в карте")


if __name__ == "__main__":
    main()
