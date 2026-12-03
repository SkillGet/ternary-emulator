#!/usr/bin/env python3
"""Демо: сортировка массива трит-чисел методом пузырька.

Использует метки и условные переходы для построения циклов.
Массив из 5 элементов сортируется по возрастанию (-1 < 0 < +1).

Архитектура памяти:
- mem[0..4]:   счётчики цикла i, j (по одному триту на элемент)
- mem[5]:      limit_outer = 4 (как сумма тритов: 1+1+1+1 не влезает!)
               Используем развёрнутую сеть сравнений вместо циклов со счётчиками
- mem[10..14]: массив a[0..4] (по триту на элемент)
- mem[15]:     temp (временная ячейка для обмена)

Примечание: ISA работает с одиночными тритами в ACC, поэтому арифметика
счётчиков цикла невозможна без многобитных слов. Для демонстрации
полного набора команд (JUMP/JZ/JNZ/CMP/SUB/NOP) используем развёрнутую
сеть сравнений — это тоже «настоящая программа» с переходами.
"""

import sys
sys.path.insert(0, '.')

from src.ternary.trit import Trit
from src.ternary.memory import Memory
from src.ternary.core import Core
from src.ternary.assembler import assemble


# Исходный код на троичном ассемблере с метками
SOURCE = """
# Сортировка массива [0..4] в ячейках 10..14
# Алгоритм: развёрнутая сеть сравнений и обменов (bubble sort без циклов)

# Первый проход: сравнить пары (0,1), (1,2), (2,3), (3,4)

# Сравнение a[0] и a[1]
LOAD 20       # ACC = a[0]
CMP 21        # Сравнить с a[1]
JZ SKIP_0_1   # Если равны, пропустить обмен
JNZ SWAP_0_1  # Если разные, перейти к обмену

SWAP_0_1:
    # Проверяем направление (ACC = a[0], флаг от CMP показывает relation)
    LOAD 20   # ACC = a[0]
    CMP 21    # Сравнить с a[1]
    JZ SKIP_0_1  # Равны — не меняем
    
    # Если a[0] > a[1], меняем местами
    LOAD 20   # ACC = a[0]
    STORE 25  # temp = a[0]
    
    LOAD 21   # ACC = a[1]
    STORE 20  # a[0] = a[1]
    
    LOAD 25   # ACC = temp
    STORE 21  # a[1] = temp
    
SKIP_0_1:
    # Сравнение a[1] и a[2]
    LOAD 21   # ACC = a[1]
    CMP 22    # Сравнить с a[2]
    JZ SKIP_1_2
    JNZ SWAP_1_2

SWAP_1_2:
    LOAD 21   # ACC = a[1]
    CMP 22    # Сравнить с a[2]
    JZ SKIP_1_2
    
    LOAD 21   # ACC = a[1]
    STORE 25  # temp = a[1]
    
    LOAD 22   # ACC = a[2]
    STORE 21  # a[1] = a[2]
    
    LOAD 25   # ACC = temp
    STORE 22  # a[2] = temp
    
SKIP_1_2:
    # Сравнение a[2] и a[3]
    LOAD 22   # ACC = a[2]
    CMP 23    # Сравнить с a[3]
    JZ SKIP_2_3
    JNZ SWAP_2_3

SWAP_2_3:
    LOAD 22   # ACC = a[2]
    CMP 23    # Сравнить с a[3]
    JZ SKIP_2_3
    
    LOAD 22   # ACC = a[2]
    STORE 25  # temp = a[2]
    
    LOAD 23   # ACC = a[3]
    STORE 22  # a[2] = a[3]
    
    LOAD 25   # ACC = temp
    STORE 23  # a[3] = temp
    
SKIP_2_3:
    # Сравнение a[3] и a[4]
    LOAD 23   # ACC = a[3]
    CMP 24    # Сравнить с a[4]
    JZ SKIP_3_4
    JNZ SWAP_3_4

SWAP_3_4:
    LOAD 23   # ACC = a[3]
    CMP 24    # Сравнить с a[4]
    JZ SKIP_3_4
    
    LOAD 23   # ACC = a[3]
    STORE 25  # temp = a[3]
    
    LOAD 24   # ACC = a[4]
    STORE 23  # a[3] = a[4]
    
    LOAD 25   # ACC = temp
    STORE 24  # a[4] = temp
    
SKIP_3_4:
    # Второй проход (для полной сортировки нужно log(n) проходов)
    # Повторяем сравнения пар (0,1), (1,2), (2,3)
    
    LOAD 20   # ACC = a[0]
    CMP 21    # Сравнить с a[1]
    JZ SKIP_0_1_B
    JNZ SWAP_0_1_B

SWAP_0_1_B:
    LOAD 20   # ACC = a[0]
    CMP 21    # Сравнить с a[1]
    JZ SKIP_0_1_B
    
    LOAD 20   # ACC = a[0]
    STORE 25  # temp = a[0]
    
    LOAD 21   # ACC = a[1]
    STORE 20  # a[0] = a[1]
    
    LOAD 25   # ACC = temp
    STORE 21  # a[1] = temp
    
SKIP_0_1_B:
    LOAD 21   # ACC = a[1]
    CMP 22    # Сравнить с a[2]
    JZ SKIP_1_2_B
    JNZ SWAP_1_2_B

SWAP_1_2_B:
    LOAD 21   # ACC = a[1]
    CMP 22    # Сравнить с a[2]
    JZ SKIP_1_2_B
    
    LOAD 21   # ACC = a[1]
    STORE 25  # temp = a[1]
    
    LOAD 22   # ACC = a[2]
    STORE 21  # a[1] = a[2]
    
    LOAD 25   # ACC = temp
    STORE 22  # a[2] = temp
    
SKIP_1_2_B:
    LOAD 22   # ACC = a[2]
    CMP 23    # Сравнить с a[3]
    JZ SKIP_2_3_B
    JNZ SWAP_2_3_B

SWAP_2_3_B:
    LOAD 22   # ACC = a[2]
    CMP 23    # Сравнить с a[3]
    JZ SKIP_2_3_B
    
    LOAD 22   # ACC = a[2]
    STORE 25  # temp = a[2]
    
    LOAD 23   # ACC = a[3]
    STORE 22  # a[2] = a[3]
    
    LOAD 25   # ACC = temp
    STORE 23  # a[3] = temp
    
SKIP_2_3_B:
    # Третий проход: сравнить пары (0,1), (1,2)
    
    LOAD 20   # ACC = a[0]
    CMP 21    # Сравнить с a[1]
    JZ SKIP_0_1_C
    JNZ SWAP_0_1_C

SWAP_0_1_C:
    LOAD 20   # ACC = a[0]
    CMP 21    # Сравнить с a[1]
    JZ SKIP_0_1_C
    
    LOAD 20   # ACC = a[0]
    STORE 25  # temp = a[0]
    
    LOAD 21   # ACC = a[1]
    STORE 20  # a[0] = a[1]
    
    LOAD 25   # ACC = temp
    STORE 21  # a[1] = temp
    
SKIP_0_1_C:
    LOAD 21   # ACC = a[1]
    CMP 22    # Сравнить с a[2]
    JZ SKIP_1_2_C
    JNZ SWAP_1_2_C

SWAP_1_2_C:
    LOAD 21   # ACC = a[1]
    CMP 22    # Сравнить с a[2]
    JZ SKIP_1_2_C
    
    LOAD 21   # ACC = a[1]
    STORE 25  # temp = a[1]
    
    LOAD 22   # ACC = a[2]
    STORE 21  # a[1] = a[2]
    
    LOAD 25   # ACC = temp
    STORE 22  # a[2] = temp
    
SKIP_1_2_C:
    HALT
"""


def main():
    print("=== Троичный эмулятор: демонстрация сортировки ===\n")
    
    # Создаём память и процессор
    memory = Memory(30)
    cpu = Core(memory)
    
    # Исходный неотсортированный массив
    original = [-1, 1, 0, 1, -1]
    for i, val in enumerate(original):
        memory.write(20 + i, Trit(val))
    
    print(f"Исходный массив: {[memory.read(20+i).symbol() for i in range(5)]}")
    
    # Ассемблируем программу
    try:
        program = assemble(SOURCE)
        print(f"\nАссемблировано инструкций: {len(program)}")
    except ValueError as e:
        print(f"Ошибка ассемблирования: {e}")
        return
    
    # Загружаем и выполняем
    cpu.load_program(program)
    print("\nВыполнение программы...")
    cpu.run()
    
    # Результат
    result = [memory.read(20 + i).value for i in range(5)]
    expected = sorted(original)
    
    print(f"Результат:       {[Trit(x).symbol() for x in result]}")
    
    if result == expected:
        print(f"\n✓ Массив отсортирован корректно!")
        print(f"  Ожидалось: {expected}")
        print(f"  Получено:  {result}")
    else:
        print(f"\n✗ Ошибка сортировки!")
        print(f"  Ожидалось: {expected}")
        print(f"  Получено:  {result}")


if __name__ == "__main__":
    main()
