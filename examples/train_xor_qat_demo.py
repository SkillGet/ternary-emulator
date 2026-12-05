#!/usr/bin/env python3
"""Демо: обучение XOR методом Quantization-Aware Training."""
import sys
sys.path.insert(0, '.')

from src.neural.trainer import QATTernaryTrainer
from src.neural.perceptron import xor_dataset


def main():
    print("=== Обучение XOR методом QAT ===")
    print("Continuous weights + soft sign activation → ternary quantization\n")
    
    data = xor_dataset()
    print("Датасет:")
    for (x1, x2), y in data:
        print(f"  ({x1:+d},{x2:+d}) -> {y:+d}")
    
    trainer = QATTernaryTrainer(
        n_inputs=2, n_hidden=2, 
        learning_rate=0.05, momentum=0.9, temperature=10.0
    )
    
    print("\nОбучение...")
    history, best_soft_acc, final_hard_acc = trainer.train_qat(data, epochs=500, verbose=True)
    
    print("\nФинальные квантованные веса:")
    for i, w in enumerate(trainer.hidden_weights):
        print(f"  H{i+1} = {w}")
    print(f"  Output = {trainer.output_weight}")
    
    print(f"\nРезультаты:")
    print(f"  Best soft accuracy: {best_soft_acc:.2%}")
    print(f"  Final hard accuracy: {final_hard_acc:.2%}")
    
    if final_hard_acc == 1.0:
        print("\n✓ XOR выучен методом QAT!")
    elif final_hard_acc >= 0.75:
        print("\n⚠ Частичный успех — тюнинг параметров.")
    else:
        print("\n✗ QAT тоже не сошёлся — фиксируем как negative result.")


if __name__ == "__main__":
    main()
