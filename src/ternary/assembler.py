"""Простейший троичный ассемблер.

Преобразует текстовую программу в список инструкций для Core.

Формат входных данных (по одной инструкции на строку):
    LOAD <addr>
    STORE <addr>
    ADD <addr>
    SUB <addr>
    CMP <addr>
    JUMP <addr>
    JZ <addr>
    JNZ <addr>
    NOP
    HALT

Комментарии начинаются с '#'. Пустые строки игнорируются.
"""

from .core import (
    OP_HALT, OP_LOAD, OP_STORE, OP_ADD,
    OP_SUB, OP_CMP, OP_JUMP, OP_JZ, OP_JNZ, OP_NOP,
)

# Маппинг мнемоник на коды операций
MNEMONICS = {
    "LOAD": OP_LOAD,
    "STORE": OP_STORE,
    "ADD": OP_ADD,
    "SUB": OP_SUB,
    "CMP": OP_CMP,
    "JUMP": OP_JUMP,
    "JZ": OP_JZ,
    "JNZ": OP_JNZ,
    "NOP": OP_NOP,
    "HALT": OP_HALT,
}

# Операции без аргумента
NO_ARG_OPS = {OP_HALT, OP_NOP}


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

        if op in NO_ARG_OPS:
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
