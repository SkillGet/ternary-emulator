"""Тесты троичного перцептрона."""
import unittest
from src.neural.perceptron import (
    dot, sign, neuron, xor_dataset, forward, search_weights, run_on_emulator
)


class TestPerceptronMath(unittest.TestCase):
    def test_dot_basic(self):
        self.assertEqual(dot((1, 0, -1), (5, 10, 3)), 2)

    def test_sign_function(self):
        self.assertEqual(sign(8), 1)
        self.assertEqual(sign(-20), -1)
        self.assertEqual(sign(0), 0)

    def test_xor_dataset_shape(self):
        data = xor_dataset()
        self.assertEqual(len(data), 4)
        ys = [y for _, y in data]
        self.assertIn(1, ys)
        self.assertIn(-1, ys)


class TestWeightSearch(unittest.TestCase):
    def test_search_returns_list(self):
        sols = search_weights()
        self.assertIsInstance(sols, list)
        self.assertGreater(len(sols), 0, "Должно быть хотя бы одно решение XOR")

    def test_solutions_verified_by_forward(self):
        data = xor_dataset()
        for w1, w2, w3 in search_weights(data)[:5]:
            for (x1, x2), y in data:
                self.assertEqual(forward(x1, x2, w1, w2, w3), y)


class TestEmulatorInference(unittest.TestCase):
    def test_run_on_emulator_matches_model(self):
        """Главный научный результат: эмулятор повторяет модель на всех примерах."""
        data = xor_dataset()
        sols = search_weights(data)
        if not sols:
            self.skipTest("Нет решений для проверки")
        w1, w2, w3 = sols[0]
        results = run_on_emulator(w1, w2, w3, data)
        sym = {1: "+", -1: "-", 0: "0"}
        for (x1, x2), expected, got in results:
            self.assertEqual(sym[expected], got,
                             f"model/emulator mismatch at ({x1},{x2})")


if __name__ == "__main__":
    unittest.main()


class TestCompression(unittest.TestCase):
    """Измерение размера моделей в разных представлениях."""

    def test_xor_weight_count(self):
        from src.neural.compression import count_weights, XOR_PERCEPTRON
        # Слой 1: 3*2 + 2 = 8; Слой 2: 3*1 + 1 = 4; итого 12
        self.assertEqual(count_weights(XOR_PERCEPTRON), 12)

    def test_compression_ratio(self):
        from src.neural.compression import xor_report
        r = xor_report()
        # fp16 = 12*16 = 192 бит; BitNet ≈ 12*log2(3) ≈ 19.02 бит
        self.assertEqual(r["fp16_bits"], 192)
        self.assertAlmostEqual(r["bitnet_bits"], 19.02, places=1)
        # Соотношение ≈ 10x
        self.assertGreater(r["compression_vs_fp16_x"], 9.5)
        self.assertLess(r["compression_vs_fp16_x"], 10.5)

    def test_mnist_like_scale(self):
        from src.neural.compression import mnist_like_report
        r = mnist_like_report()
        self.assertGreater(r["n_weights"], 25000)
        self.assertGreater(r["fp16_bytes"], 50000)
        self.assertLess(r["bitnet_bytes"], 6000)


class TestCubeClassification(unittest.TestCase):
    """Классификация 8 вершин 3D-куба — масштабирование троичного перцептрона."""

    def test_cube_dataset_shape(self):
        from src.neural.perceptron import cube3d_dataset
        data = cube3d_dataset()
        self.assertEqual(len(data), 8)
        labels = [y for _, y in data]
        self.assertIn(1, labels)
        self.assertIn(-1, labels)
        self.assertEqual(labels.count(1), 4)
        self.assertEqual(labels.count(-1), 4)

    def test_search_finds_solution(self):
        from src.neural.perceptron import search_cube_solution, cube3d_dataset, forward_3d
        sol = search_cube_solution()
        self.assertIsNotNone(sol, "Не найдено решение для 3D-куба")
        data = cube3d_dataset()
        for (x, y, z), label in data:
            pred = forward_3d(x, y, z, sol["hidden"], sol["output"])
            self.assertEqual(pred, label, f"Ошибка на ({x},{y},{z})")

    def test_solution_size(self):
        from src.neural.compression import count_weights
        # Архитектура (4,4) + (5,1) = 4*4+4 + 5*1+1 = 25 весов
        layers = [(4, 4), (5, 1)]
        self.assertEqual(count_weights(layers), 26)


class TestCubeEmulatorVerification(unittest.TestCase):
    """Верификация решения куба на реальном эмуляторе через DOT_PROD."""

    def test_run_cube_on_emulator_matches_model(self):
        from src.neural.perceptron import (
            cube3d_dataset, search_cube_solution, forward_3d, run_cube_on_emulator
        )
        sol = search_cube_solution()
        self.assertIsNotNone(sol)
        hidden = sol["hidden"]
        output = sol["output"]
        
        data = cube3d_dataset()
        sym = {1: "+", -1: "-", 0: "0"}
        results = run_cube_on_emulator(hidden, output)
        
        for (x, y, z), expected, got in results:
            model_pred = forward_3d(x, y, z, hidden, output)
            self.assertEqual(sym[model_pred], got,
                             f"model/emulator mismatch at ({x},{y},{z})")
            self.assertEqual(expected, model_pred,
                             f"model error at ({x},{y},{z})")


class TestCubeEmulatorVerification(unittest.TestCase):
    """Верификация решения куба на реальном эмуляторе через DOT_PROD."""

    def test_run_cube_on_emulator_matches_model(self):
        from src.neural.perceptron import (
            cube3d_dataset, search_cube_solution, forward_3d, run_cube_on_emulator
        )
        sol = search_cube_solution()
        self.assertIsNotNone(sol)
        hidden = sol["hidden"]
        output = sol["output"]
        
        data = cube3d_dataset()
        sym = {1: "+", -1: "-", 0: "0"}
        results = run_cube_on_emulator(hidden, output)
        
        for (x, y, z), expected, got in results:
            model_pred = forward_3d(x, y, z, hidden, output)
            self.assertEqual(sym[model_pred], got,
                             f"model/emulator mismatch at ({x},{y},{z})")
            self.assertEqual(expected, model_pred,
                             f"model error at ({x},{y},{z})")


class TestBinaryImpossibility(unittest.TestCase):
    """Научный finding: бинарные сети с {0,1} весами не решают XOR."""

    def test_binary_cannot_solve_xor(self):
        """Полный перебор всех 512 конфигураций даёт 0 решений."""
        from src.neural.perceptron import search_binary_weights, binary_xor_dataset
        data = binary_xor_dataset()
        sols = search_binary_weights(data)
        self.assertEqual(len(sols), 0,
            "Unexpected solution found — revisit Minsky-Papert extension claim")

    def test_ternary_solves_where_binary_fails(self):
        """Троичная сеть находит решения там, где бинарная не может."""
        from src.neural.perceptron import search_weights, xor_dataset
        data = xor_dataset()
        ternary_sols = search_weights(data)
        self.assertGreater(len(ternary_sols), 0,
            "Ternary should always find XOR solutions")



class TestBipolarComparison(unittest.TestCase):
    """Честное сравнение трёх алфавитов весов на XOR (stage41)."""

    def test_bipolar_solves_xor(self):
        from src.neural.perceptron import search_bipolar_weights
        sols = search_bipolar_weights()
        self.assertEqual(len(sols), 16,
            "Bipolar exhaustive count changed - recheck neuron definition")

    def test_bipolar_density_higher_than_ternary(self):
        from src.neural.perceptron import search_bipolar_weights, search_weights, xor_dataset
        n_bip = len(search_bipolar_weights())
        n_ter = len(search_weights(xor_dataset()))
        dens_bip = n_bip / 512.0
        dens_ter = n_ter / 19683.0
        self.assertGreater(dens_bip, dens_ter,
            "Expected bipolar solution density > ternary for XOR")



class TestSTEConvergence(unittest.TestCase):
    """Corrected finding (stage42): fixed STE converges on XOR."""

    def test_fixed_ste_converges_seed0(self):
        from src.neural.trainer import STETrainerFixed
        from src.neural.perceptron import xor_dataset
        tr = STETrainerFixed(n_inputs=2, n_hidden=2, seed=0)
        _, best = tr.train(xor_dataset(), epochs=400, verbose=False)
        self.assertEqual(best, 1.0)

    def test_fixed_ste_converges_seed6(self):
        from src.neural.trainer import STETrainerFixed
        from src.neural.perceptron import xor_dataset
        tr = STETrainerFixed(n_inputs=2, n_hidden=2, seed=6)
        _, best = tr.train(xor_dataset(), epochs=400, verbose=False)
        self.assertEqual(best, 1.0)



class TestSTEParity3(unittest.TestCase):
    """Positive result (stage43): corrected STE solves parity-3."""

    def test_fixed_ste_converges_parity3(self):
        from src.neural.trainer import STETrainerFixed
        from src.neural.perceptron import cube3d_dataset
        tr = STETrainerFixed(n_inputs=3, n_hidden=6, seed=2)
        _, best = tr.train(cube3d_dataset(), epochs=600, verbose=False)
        self.assertEqual(best, 1.0)



class TestLearnedNetOnEmulator(unittest.TestCase):
    """Capstone (stage44): STE-learned XOR runs on native emulator via DOT_PROD."""

    def test_ste_learned_xor_runs_on_emulator(self):
        from src.neural.trainer import STETrainerFixed
        from src.neural.perceptron import xor_dataset, run_on_emulator
        tr = STETrainerFixed(n_inputs=2, n_hidden=2, seed=0)
        _, best = tr.train(xor_dataset(), epochs=400, verbose=False)
        self.assertEqual(best, 1.0)
        hw, ow = tr.weights()
        sym = {1: "+", -1: "-", 0: "0"}
        res = run_on_emulator(hw[0], hw[1], ow, xor_dataset())
        for (x1, x2), exp, got in res:
            self.assertEqual(sym[exp], got)
