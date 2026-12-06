# Ternary Emulator

![tests](https://img.shields.io/badge/tests-passing-brightgreen)
![python](https://img.shields.io/badge/python-3.x-blue)
![tag](https://img.shields.io/badge/tag-v1.6--learned--on--hardware-orange)

A software emulator of a **balanced-ternary** ({-1, 0, +1}) processor with a native
`DOT_PROD` instruction, plus a research module for training and verifying discrete
neural networks on it.

## Verified results (scoped to measured evidence)

| Result | Status | Evidence |
|--------|--------|----------|
| XOR solved by ternary net | positive | 16 solutions; emulator 4/4 |
| parity-3 solved | positive | exhaustive + STE; emulator 8/8 |
| STE trains ternary nets | positive | 8/8 seeds XOR; learned net verified on emulator |
| Storage density vs fp16 | engineering | ~x10 compression table |
| {0,1} weights cannot do XOR | known fact | monotonicity; 0/512 configs |
| parity-4 not solved in our runs | observation | STE plateaus 88% (N<=16); not a proven bound |

## Quickstart

```bash
python -m unittest discover -s tests
python examples/ternary_xor_demo.py
python examples/ternary_cube_demo.py
python examples/network_comparison_table.py
python examples/model_compression_demo.py
```

## Repository structure

- `src/ternary/` - core, memory, ISA (25 instructions incl. DOT_PROD)
- `src/neural/` - perceptron, weight search, STE trainer, compression analysis
- `examples/` - runnable demos
- `tests/` - unit tests (fast suite green)
- `docs/findings/` - scientific findings, including corrections

## Honesty note

Early commits contained overclaimed findings. These were re-tested and corrected
in stages 41-44 (see `docs/findings/`). All current claims are limited to what the
test suite and the native emulator actually verify. Negative or incomplete results
are labeled as observations, not theoretical bounds.

## License

Research prototype. ## License

MIT License. See [LICENSE](LICENSE).
