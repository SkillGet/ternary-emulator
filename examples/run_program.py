"""Демо: собрать программу на ассемблере и выполнить в эмуляторе."""
import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.ternary import Trit, Memory, Core, assemble


# Исходный код программы на троичном ассемблере
SOURCE = """
# Сложение двух тритов: mem[5] + mem[6] -> mem[7]
LOAD 5      # ACC <- mem[5] (= +1)
ADD 6       # ACC <- ACC + mem[6] (= -1 из-за переноса)
STORE 7     # mem[7] <- ACC
HALT        # остановка
"""

# Создаём память и ядро
mem = Memory(10)
cpu = Core(mem)

# Инициализируем данные: mem[5]=+1, mem[6]=+1
mem.write(5, Trit(1))
mem.write(6, Trit(1))

print("=== ДО ВЫПОЛНЕНИЯ ===")
print(f"mem[5] = {mem.read(5).symbol()}")
print(f"mem[6] = {mem.read(6).symbol()}")
print(f"mem[7] = {mem.read(7).symbol()}")

# Собираем программу из текста
program = assemble(SOURCE)
print("\n=== ПРОГРАММА ПОСЛЕ АССЕМБЛИРОВАНИЯ ===")
for i, instr in enumerate(program):
    print(f"  [{i}] {instr}")

# Загружаем и запускаем
cpu.load_program(program)
cpu.run()

print("\n=== ПОСЛЕ ВЫПОЛНЕНИЯ ===")
print(f"ACC (итог) = {cpu.acc.symbol()}")
print(f"mem[7]     = {mem.read(7).symbol()}")
print(f"\nДамп памяти [0..9]: {mem.dump()}")
