#!/usr/bin/env python3
"""Демо: сжатие весов нейросети — fp16 vs BitNet vs нативные триты."""
import sys
sys.path.insert(0, '.')

from src.neural.compression import (
    xor_report, mnist_like_report, simple_classifier_report
)


def print_report(r):
    print(f"\n=== {r['name']} ===")
    print(f"  Слои: {r['layers']}")
    print(f"  Весов: {r['n_weights']}")
    print(f"  fp16:    {r['fp16_bits']:.0f} бит = {r['fp16_bytes']:.2f} байт")
    print(f"  BitNet:  {r['bitnet_bits']:.2f} бит = {r['bitnet_bytes']:.2f} байт")
    print(f"  Триты:   {r['native_trit_cells']} ячеек (без упаковки)")
    print(f"  Сжатие vs fp16: ×{r['compression_vs_fp16_x']}")


def main():
    print("=== Сравнение представлений весов нейросетей ===")
    print("Цель: показать преимущество нативной троичной архитектуры\n")
    
    reports = [xor_report(), simple_classifier_report(), mnist_like_report()]
    for r in reports:
        print_report(r)
    
    print("\n=== Вывод для препринта ===")
    print("• Нативная троичная архитектура сохраняет BitNet-уровень сжатия (×10 vs fp16);")
    print("• При этом НЕ требует bit-packing/unpacking — каждая ячейка = один вес;")
    print("• DOT_PROD читает веса напрямую, без распаковки → меньше инструкций, ниже энергопотребление.")


if __name__ == "__main__":
    main()
