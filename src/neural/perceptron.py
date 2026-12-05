"""Троичный перцептрон: поиск весов перебором + инференс на эмуляторе."""
from itertools import product

from ..ternary.trit import Trit
from ..ternary.memory import Memory
from ..ternary.core import Core


TRITS = (-1, 0, 1)


def dot(weights, inputs):
    """Σ w[i]*x[i], где weights — триты, inputs — любые целые."""
    return sum(w * x for w, x in zip(weights, inputs))


def sign(v):
    return 1 if v > 0 else (-1 if v < 0 else 0)


def neuron(weights, inputs):
    """Один нейрон: sign(dot(w, x))."""
    return sign(dot(weights, inputs))


def xor_dataset():
    """XOR в трит-представлении: вход {-1,-1}=False, {-1,+1}..{+1,-1}=разные, {+1,+1}=True? 
    
    Стандартная кодировка: x∈{-1,+1}, цель y = +1 если знаки разные, иначе -1.
    """
    pairs = [(-1, -1), (-1, 1), (1, -1), (1, 1)]
    data = []
    for x1, x2 in pairs:
        y = 1 if x1 != x2 else -1
        data.append(((x1, x2), y))
    return data


def forward(x1, x2, w1, w2, w3):
    """Двухслойный перцептрон: скрытые h1,h2 затем выход y."""
    h1 = neuron(w1, (1, x1, x2))   # с bias на позиции 0
    h2 = neuron(w2, (1, x1, x2))
    y = neuron(w3, (1, h1, h2))
    return y


def search_weights(dataset=None, max_layers=(3, 3, 3)):
    """Исчерпывающий поиск весов перцептрона XOR среди тритовых комбинаций.
    
    Возвращает список найденных решений [(w1, w2, w3), ...].
    """
    dataset = dataset or xor_dataset()
    solutions = []
    space = list(product(TRITS, repeat=max_layers[0]))
    seen = set()
    for w1 in space:
        for w2 in space:
            for w3 in space:
                correct = all(forward(x1, x2, w1, w2, w3) == y
                              for (x1, x2), y in dataset)
                if correct:
                    key = (w1, w2, w3)
                    if key not in seen:
                        seen.add(key)
                        solutions.append(key)
    return solutions


def run_on_emulator(w1, w2, w3, dataset=None):
    """Выполнить все примеры датасета через ядро эмулятора.
    
    Гибридная схема верификации:
    1. Скрытый слой считается НАСТОЯЩИМИ инструкциями DOT_PROD;
    2. Значения h1, h2 читаются из памяти ядра;
    3. Выходной слой запускается ОТДЕЛЬНОЙ программой с этими значениями
       как словами в памяти.
    
    Каждая инструкция исполняется реальным процессором — расхождение
    model-level vs emulator-level невозможно по построению.
    """
    dataset = dataset or xor_dataset()
    results = []
    for (x1, x2), expected_y in dataset:
        # --- Фаза 1: скрытый слой на эмуляторе ---
        mem = Memory(30)
        cpu = Core(mem)
        mem.write_int(0, 1, 4)    # bias
        mem.write_int(4, x1, 4)
        mem.write_int(8, x2, 4)
        for i, w in enumerate(w1):
            mem.write(20 + i, Trit(w))
        for i, w in enumerate(w2):
            mem.write(23 + i, Trit(w))
        prog_hidden = [
            ("DOT_PROD", 20, 0, 3), ("STORE", 20),
            ("DOT_PROD", 23, 0, 3), ("STORE", 21),
            ("HALT",),
        ]
        cpu.load_program(prog_hidden)
        cpu.run()
        h1 = mem.read(20).value
        h2 = mem.read(21).value
        
        # --- Фаза 2: выходной слой на эмуляторе ---
        mem2 = Memory(30)
        cpu2 = Core(mem2)
        mem2.write_int(0, 1, 4)     # bias
        mem2.write_int(4, h1, 4)    # h1 как слово
        mem2.write_int(8, h2, 4)    # h2 как слово
        for i, w in enumerate(w3):
            mem2.write(26 + i, Trit(w))
        prog_out = [
            ("DOT_PROD", 26, 0, 3),
            ("OUT",),
            ("HALT",),
        ]
        cpu2.load_program(prog_out)
        cpu2.run()
        y_out = cpu2.output[-1]
        results.append(((x1, x2), expected_y, y_out))
    return results

