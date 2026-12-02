"""Простейший троичный ассемблер.

Преобразует текстовую программу в список инструкций для Core.

Формат входных данных (по одной инструкции на строку):
    LOAD <addr>
    STORE <addr>
    ADD <addr>
    HALT

Комментарии начинаются с '#'. Пустые строки игнорируются.
"""
from .core import OP_HALT, OP_LOAD, OP_STORE, OP_ADD


# Маппинг мнемоник на коды операций
MNEMONICS = {
    "LOAD": OP_LOAD,
    "STORE": OP_STORE,
    "ADD": OP_ADD,
    "HALT": OP_HALT,
}


def assemble(source: str) -> list:
    """Собрать программу из текста.

    Args:
        source: многострочный текст программы

    Returns:
        Список инструкций в формате Core: [(OP_LOAD, addr), ...]

    Raises:
        ValueError: при неизвестной мнемонике или некорректном аргументе
    """
    program = []
    for line_no, raw_line in enumerate(source.splitlines(), start=1):
        # Убираем комментарии и пробелы
        line = raw_line.split("#")[0].strip()
        if not line:
            continue

        parts = line.split()
        mnemonic = parts[0].upper()

        if mnemonic not in MNEMONICS:
            raise ValueError(
                f"Line {line_no}: unknown mnemonic '{parts[0]}'"
            )

        op = MNEMONICS[mnemonic]

        if op == OP_HALT:
            program.append((op,))
        else:
            if len(parts) < 2:
                raise ValueError(
                    f"Line {line_no}: '{mnemonic}' requires an address"
                )
            try:
                addr = int(parts[1])
            except ValueError:
                raise ValueError(
                    f"Line {line_no}: invalid address '{parts[1]}'"
                )
            program.append((op, addr))

    return program
