"""Простейший троичный ассемблер с поддержкой меток.

Преобразует текстовую программу в список инструкций для Core.

Формат входных данных (по одной инструкции на строку):
    LABEL:              # метка (строка, заканчивающаяся ':')
    LOAD <addr>         # адрес может быть числом или меткой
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
    OP_LOAD_CONST_ZERO, OP_LOAD_CONST_ONE, OP_LOAD_CONST_NEG,
    OP_LOAD_CONST, OP_ADD_TEMP, OP_SUB_TEMP, OP_CMP_TEMP,
    OP_JPOS, OP_JNEG,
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
    "JPOS": OP_JPOS,
    "JNEG": OP_JNEG,
    "HALT": OP_HALT,
    "LOAD_CONST": OP_LOAD_CONST,
    "ADD_TEMP": OP_ADD_TEMP,
    "SUB_TEMP": OP_SUB_TEMP,
    "CMP_TEMP": OP_CMP_TEMP,
    "LOAD_CONST_ZERO": OP_LOAD_CONST_ZERO,
    "LOAD_CONST_ONE": OP_LOAD_CONST_ONE,
    "LOAD_CONST_NEG": OP_LOAD_CONST_NEG,
}

# Операции без аргумента
NO_ARG_OPS = {OP_HALT, OP_NOP}


def assemble(source: str) -> list:
    """Собрать программу из текста (двухпроходный ассемблер).

    Args:
        source: многострочный текст программы

    Returns:
        Список инструкций в формате Core: [(OP_LOAD, addr), ...]

    Raises:
        ValueError: при неизвестной мнемонике, некорректном аргументе
                    или неразрешённой метке
    """
    # === Первый проход: собираем метки и индексы инструкций ===
    labels = {}          # имя метки -> индекс инструкции
    instructions = []    # [(op, raw_arg, line_no), ...]

    for line_no, raw_line in enumerate(source.splitlines(), start=1):
        line = raw_line.split("#")[0].strip()
        if not line:
            continue

        # Строка-метка: "LABEL:"
        if line.endswith(":"):
            label_name = line[:-1].strip().upper()
            if label_name in labels:
                raise ValueError(f"Line {line_no}: duplicate label '{label_name}'")
            labels[label_name] = len(instructions)
            continue

        parts = line.split()
        mnemonic = parts[0].upper()

        if mnemonic not in MNEMONICS:
            raise ValueError(
                f"Line {line_no}: unknown mnemonic '{parts[0]}'"
            )

        op = MNEMONICS[mnemonic]

        if op in NO_ARG_OPS:
            instructions.append((op, None, line_no))
        else:
            if len(parts) < 2:
                raise ValueError(
                    f"Line {line_no}: '{mnemonic}' requires an address"
                )
            instructions.append((op, parts[1], line_no))

    # === Второй проход: резолвим адреса (числа и метки) ===
    program = []
    for op, raw_arg, line_no in instructions:
        if raw_arg is None:
            program.append((op,))
            continue

        # Пробуем как метку сначала
        label_key = raw_arg.upper()
        if label_key in labels:
            program.append((op, labels[label_key]))
            continue

        # Иначе как число
        try:
            addr = int(raw_arg)
        except ValueError:
            raise ValueError(
                f"Line {line_no}: unresolved label or invalid address '{raw_arg}'"
            )
        program.append((op, addr))

    return program
