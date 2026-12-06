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



def cube3d_dataset():
    """8 вершин куба {-1,+1}³ с меткой parity (чётность числа минусов)."""
    from itertools import product
    data = []
    for x, y, z in product((-1, 1), repeat=3):
        neg_count = sum(1 for v in (x, y, z) if v == -1)
        label = 1 if neg_count % 2 == 0 else -1
        data.append(((x, y, z), label))
    return data


def forward_3d(x, y, z, hidden_weights, output_weight):
    """Двухслойная сеть для 3D: 4 скрытых нейрона + выход."""
    hs = []
    for w in hidden_weights:
        h = neuron(w, (1, x, y, z))
        hs.append(h)
    y_out = neuron(output_weight, tuple([1] + hs))
    return y_out


def search_cube_solution(hidden_weights=None):
    """Подбор выходного слоя для классификации 3D-куба.
    
    При hidden_weights=None использует известные рабочие веса
    (найденные перебором 200 конфигураций по 6 нейронов).
    """
    dataset = cube3d_dataset()
    
    if hidden_weights is None:
        # Проверенные веса из эмпирического поиска
        hidden_weights = [
            (1, 1, 0, -1),
            (-1, -1, 0, -1),
            (0, 1, -1, 1),
            (-1, 0, 0, 0),
            (1, 1, 0, 1),
            (0, -1, -1, 1),
        ]
    
    n_h = len(hidden_weights)
    out_space = list(product(TRITS, repeat=n_h + 1))
    
    for ow in out_space:
        correct = all(forward_3d(x, y, z, hidden_weights, ow) == label
                      for (x, y, z), label in dataset)
        if correct:
            return {"hidden": hidden_weights, "output": ow}
    return None



def run_cube_on_emulator(hidden_weights, output_weight):
    """Выполнить все 8 примеров куба через ядро эмулятора.
    
    Гибридная схема:
    - Скрытый слой (6 нейронов) считается НАСТОЯЩИМИ DOT_PROD;
    - Выходной слой запускается отдельной программой с h1..h6 как словами.
    """
    dataset = cube3d_dataset()
    results = []
    n_h = len(hidden_weights)
    
    for (x, y, z), expected_label in dataset:
        # --- Фаза 1: скрытый слой ---
        mem = Memory(60)
        cpu = Core(mem)
        mem.write_int(0, 1, 4)    # bias
        mem.write_int(4, x, 4)
        mem.write_int(8, y, 4)
        mem.write_int(12, z, 4)
        
        # Веса скрытого слоя: каждый нейрон занимает 4 трита
        # Размещаем веса в адресах >= 20 (вне словесной зоны)
        for ni, w in enumerate(hidden_weights):
            base = 20 + ni * 4
            for i, wt in enumerate(w):
                mem.write(base + i, Trit(wt))
        
        prog_hidden = []
        for ni in range(n_h):
            base = 20 + ni * 4
            store_addr = 50 + ni   # ячейки хранения h_i
            prog_hidden.append(("DOT_PROD", base, 0, 4))
            prog_hidden.append(("STORE", store_addr))
        prog_hidden.append(("HALT",))
        
        cpu.load_program(prog_hidden)
        cpu.run()
        
        h_values = [mem.read(50 + ni).value for ni in range(n_h)]
        
        # --- Фаза 2: выходной слой ---
        mem2 = Memory(60)
        cpu2 = Core(mem2)
        mem2.write_int(0, 1, 4)          # bias
        for hi, hv in enumerate(h_values):
            mem2.write_int(4 + hi * 4, hv, 4)
        
        # Веса выходного слоя в адресах >= 40
        out_base = 40
        for i, ow in enumerate(output_weight):
            mem2.write(out_base + i, Trit(ow))
        
        prog_out = [
            ("DOT_PROD", out_base, 0, n_h + 1),
            ("OUT",),
            ("HALT",),
        ]
        cpu2.load_program(prog_out)
        cpu2.run()
        y_emu = cpu2.output[-1]
        
        results.append(((x, y, z), expected_label, y_emu))
    
    return results


def run_cube_on_emulator(hidden_weights, output_weight):
    """Выполнить все 8 примеров куба через ядро эмулятора.
    
    Гибридная схема:
    - Скрытый слой (6 нейронов) считается НАСТОЯЩИМИ DOT_PROD;
    - Выходной слой запускается отдельной программой с h1..h6 как словами.
    """
    dataset = cube3d_dataset()
    results = []
    n_h = len(hidden_weights)
    
    for (x, y, z), expected_label in dataset:
        # --- Фаза 1: скрытый слой ---
        mem = Memory(60)
        cpu = Core(mem)
        mem.write_int(0, 1, 4)    # bias
        mem.write_int(4, x, 4)
        mem.write_int(8, y, 4)
        mem.write_int(12, z, 4)
        
        # Веса скрытого слоя: каждый нейрон занимает 4 трита
        # Размещаем веса в адресах >= 20 (вне словесной зоны)
        for ni, w in enumerate(hidden_weights):
            base = 20 + ni * 4
            for i, wt in enumerate(w):
                mem.write(base + i, Trit(wt))
        
        prog_hidden = []
        for ni in range(n_h):
            base = 20 + ni * 4
            store_addr = 50 + ni   # ячейки хранения h_i
            prog_hidden.append(("DOT_PROD", base, 0, 4))
            prog_hidden.append(("STORE", store_addr))
        prog_hidden.append(("HALT",))
        
        cpu.load_program(prog_hidden)
        cpu.run()
        
        h_values = [mem.read(50 + ni).value for ni in range(n_h)]
        
        # --- Фаза 2: выходной слой ---
        mem2 = Memory(60)
        cpu2 = Core(mem2)
        mem2.write_int(0, 1, 4)          # bias
        for hi, hv in enumerate(h_values):
            mem2.write_int(4 + hi * 4, hv, 4)
        
        # Веса выходного слоя в адресах >= 40
        out_base = 40
        for i, ow in enumerate(output_weight):
            mem2.write(out_base + i, Trit(ow))
        
        prog_out = [
            ("DOT_PROD", out_base, 0, n_h + 1),
            ("OUT",),
            ("HALT",),
        ]
        cpu2.load_program(prog_out)
        cpu2.run()
        y_emu = cpu2.output[-1]
        
        results.append(((x, y, z), expected_label, y_emu))
    
    return results


def hypercube4d_dataset():
    """16 вершин гиперкуба {-1,+1}⁴ с меткой parity (чётность числа минусов)."""
    from itertools import product
    data = []
    for w, x, y, z in product((-1, 1), repeat=4):
        neg_count = sum(1 for v in (w, x, y, z) if v == -1)
        label = 1 if neg_count % 2 == 0 else -1
        data.append(((w, x, y, z), label))
    return data


def forward_4d(w, x, y, z, hidden_weights, output_weight):
    """Двухслойная сеть для 4D: N скрытых нейронов + выход."""
    hs = []
    for wh in hidden_weights:
        h = neuron(wh, (1, w, x, y, z))
        hs.append(h)
    y_out = neuron(output_weight, tuple([1] + hs))
    return y_out


def search_hypercube_solution(n_hidden=8, max_trials=100):
    """Подбор выходного слоя для классификации 4D-гиперкуба.
    
    Перебираем случайные конфигурации скрытого слоя (по n_hidden нейронов)
    и для каждой — все выходные веса (3^(n_hidden+1)).
    """
    dataset = hypercube4d_dataset()
    single_neuron_weights = list(product(TRITS, repeat=5))  # bias+w+x+y+z
    
    import random
    random.seed(777)
    
    for trial in range(max_trials):
        hidden = [random.choice(single_neuron_weights) for _ in range(n_hidden)]
        out_space = list(product(TRITS, repeat=n_hidden + 1))
        
        for ow in out_space:
            correct = all(forward_4d(w, x, y, z, hidden, ow) == label
                          for (w, x, y, z), label in dataset)
            if correct:
                return {"hidden": hidden, "output": ow, "trial": trial}
    return None


def binary_xor_dataset():
    """XOR с кодировкой {0,1} вместо {-1,+1}."""
    return [((0, 0), 0), ((0, 1), 1), ((1, 0), 1), ((1, 1), 0)]


def binary_neuron(weights, inputs):
    """Бинарный нейрон: step(sum(w*x))."""
    dot = sum(w * x for w, x in zip(weights, inputs))
    return 1 if dot > 0 else 0


def search_binary_weights(dataset=None):
    """Перебор всех бинарных весов для двухслойной XOR-сети (3,2)+(3,1)."""
    from itertools import product
    BITS = (0, 1)
    
    if dataset is None:
        dataset = binary_xor_dataset()
    
    solutions = []
    # Скрытый слой: 2 нейрона по 3 веса (bias+x1+x2)
    for h1 in product(BITS, repeat=3):
        for h2 in product(BITS, repeat=3):
            hidden = (h1, h2)
            # Выходной слой: 3 веса (bias+h1+h2)
            for ow in product(BITS, repeat=3):
                correct = True
                for (x1, x2), y in dataset:
                    biased = (1, x1, x2)
                    hh1 = binary_neuron(h1, biased)
                    hh2 = binary_neuron(h2, biased)
                    out_biased = (1, hh1, hh2)
                    pred = binary_neuron(ow, out_biased)
                    if pred != y:
                        correct = False
                        break
                if correct:
                    solutions.append({"hidden": hidden, "output": ow})
    return solutions


def compare_architectures():
    """Сравнение троичной и бинарной XOR-сетей."""
    from math import log2
    
    # Троичная
    ternary_sols = search_weights(xor_dataset())
    ternary_weights = 12  # (3,2)+(3,1) = 6+6
    ternary_bits = ternary_weights * log2(3)  # ~19.02 бит
    
    # Бинарная
    binary_sols = search_binary_weights(binary_xor_dataset())
    binary_weights = 12  # та же архитектура, но {0,1}
    binary_bits = binary_weights * 1  # 12 бит
    
    return {
        "ternary": {
            "n_solutions": len(ternary_sols),
            "weights": ternary_weights,
            "bits": round(ternary_bits, 2),
            "expressiveness": "can represent negative correlations natively",
        },
        "binary": {
            "n_solutions": len(binary_sols),
            "weights": binary_weights,
            "bits": binary_bits,
            "expressiveness": "requires explicit input inversion for negation",
        },
        "ratio_bits": round(ternary_bits / binary_bits, 2),
        "ratio_solutions": round(len(ternary_sols) / max(len(binary_sols), 1), 2),
    }


BIPOLAR = (-1, 1)


def bipolar_neuron(weights, inputs):
    """Нейрон со знаковыми бинарными весами {-1,+1}, sign-активация."""
    d = sum(w * x for w, x in zip(weights, inputs))
    return 1 if d > 0 else (-1 if d < 0 else 0)


def search_bipolar_weights(dataset=None):
    """Полный перебор bipolar-весов для XOR-архитектуры (3,2)+(3,1).
    Пространство: 2^9 = 512 конфигураций. Возвращает список (h1, h2, ow)."""
    from itertools import product
    if dataset is None:
        dataset = xor_dataset()
    solutions = []
    for h1 in product(BIPOLAR, repeat=3):
        for h2 in product(BIPOLAR, repeat=3):
            for ow in product(BIPOLAR, repeat=3):
                ok = True
                for (x1, x2), y in dataset:
                    b = (1, x1, x2)
                    a1 = bipolar_neuron(h1, b)
                    a2 = bipolar_neuron(h2, b)
                    if bipolar_neuron(ow, (1, a1, a2)) != y:
                        ok = False
                        break
                if ok:
                    solutions.append((h1, h2, ow))
    return solutions
