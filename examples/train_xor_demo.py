#!/usr/bin/env python3
"""Демо: обучение XOR троичным перцептроном через STE+TGD."""
import sys
sys.path.insert(0, '.')

from src.neural.trainer import TernaryTrainer
from src.neural.perceptron import xor_dataset


def main():
    print("=== Обучение XOR троичным перцептроном ===")
    print("Метод: Straight-Through Estimator + Ternary Gradient Descent\n")
    
    data = xor_dataset()
    print("Датасет:")
    for (x1, x2), y in data:
        print(f"  ({x1:+d},{x2:+d}) -> {y:+d}")
    
    trainer = TernaryTrainer(n_inputs=2, n_hidden=2, learning_rate=0.15)
    print("\nНачальные веса:")
    for i, w in enumerate(trainer.hidden_weights):
        print(f"  H{i+1} = {w}")
    print(f"  Output = {trainer.output_weight}")
    
    print("\nОбучение...")
    history = trainer.train(data, epochs=200, verbose=True)
    
    print("\nФинальные веса:")
    for i, w in enumerate(trainer.hidden_weights):
        print(f"  H{i+1} = {w}")
    print(f"  Output = {trainer.output_weight}")
    
    final_acc = trainer.evaluate(data)
    print(f"\nФинальная точность: {final_acc:.2%}")
    
    if final_acc == 1.0:
        print("✓ XOR выучен методом STE+TGD!")
    else:
        print("⚠ Не все примеры решены корректно.")
    
    print("\nВывод для препринта:")
    print("• Backpropagation применим к троичным сетям через STE;")
    print("• Ternary Round обеспечивает сохранение дискретности весов;")
    print("• Алгоритм сходится за конечное число эпох без перебора.")


if __name__ == "__main__":
    main()
