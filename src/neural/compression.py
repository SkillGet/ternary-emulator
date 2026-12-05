"""Измерение размера нейросетей в разных представлениях."""
import math


def count_weights(layers):
    """Суммарное число весов по списку слоёв [(in_dim, out_dim), ...].
    
    Каждый слой имеет веса + bias: in_dim * out_dim + out_dim.
    """
    total = 0
    for in_dim, out_dim in layers:
        total += in_dim * out_dim + out_dim  # weights + biases
    return total


def size_bits_fp16(n_weights):
    """Размер модели fp16 в битах."""
    return n_weights * 16


def size_bits_bitnet(n_weights):
    """Размер модели BitNet b1.58 в битах (1.58 бита на вес)."""
    return n_weights * math.log2(3)


def size_trits_native(n_weights):
    """Размер модели в нативных тритовых ячейках (= числу весов)."""
    return n_weights


def compression_report(layers, name="model"):
    """Полный отчёт о размере модели в трёх представлениях."""
    n_w = count_weights(layers)
    fp16_b = size_bits_fp16(n_w)
    bitnet_b = size_bits_bitnet(n_w)
    trits_n = size_trits_native(n_w)
    
    ratio_fp16 = fp16_b / bitnet_b if bitnet_b else float('inf')
    ratio_bitnet_cells = bitnet_b / (trits_n * math.log2(3)) if trits_n else 1
    
    return {
        "name": name,
        "layers": layers,
        "n_weights": n_w,
        "fp16_bits": fp16_b,
        "fp16_bytes": fp16_b / 8,
        "bitnet_bits": round(bitnet_b, 2),
        "bitnet_bytes": round(bitnet_b / 8, 2),
        "native_trit_cells": trits_n,
        "compression_vs_fp16_x": round(ratio_fp16, 2),
        "note": "Native ternary stores 1 weight per cell without packing overhead",
    }


# Готовые конфигурации для статьи
XOR_PERCEPTRON = [(3, 2), (3, 1)]   # [bias+x1+x2 → h1,h2] then [bias+h1+h2 → y]
MNIST_LIKE_SMALL = [(785, 32), (33, 10)]  # 784 pixels + bias → hidden → digits
SIMPLE_CLASSIFIER = [(4, 3), (4, 1)]      # 3D classification example


def xor_report():
    return compression_report(XOR_PERCEPTRON, "xor_perceptron")


def mnist_like_report():
    return compression_report(MNIST_LIKE_SMALL, "mnist_like_small")


def simple_classifier_report():
    return compression_report(SIMPLE_CLASSIFIER, "simple_3d_classifier")
