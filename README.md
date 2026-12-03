# Ternary Emulator

Легковесный эмулятор сбалансированной троичной логики (-1, 0, +1)
для исследования и отладки троичных ИИ-ускорителей.

## Запуск тестов
python -m unittest discover -s tests -v

## Структура
- `src/ternary/trit.py` — базовый тип трита и арифметика
- `src/ternary/alu.py`  — троичные логические и арифметические операции

## Roadmap update (Dec 2026)
- v0.1: minimal emulator with 4 instructions
- v0.2: extended ISA (16 instructions), two-pass assembler with labels, 
        multi-bit words, bubble sort demo, TRLang compiler MVP
- Next: dynamic array indexing in TRLang, web debugger, arXiv preprint
