"""Простейший троичный ассемблер с поддержкой меток.

Формат входных данных (по одной инструкции на строку):
    LABEL:                  # метка
    LOAD <addr>             # addr: число или метка
    STORE <addr>
    ADD <addr>
    SUB <addr>
    CMP <addr>
    JUMP <addr>
    JZ <addr>
    JNZ <addr>
    JPOS <addr>
    JNEG <addr>
    LOADI <slot>
    STOREI <slot>
    LOADW_CONST <slot> <N>  # два аргумента
    ADDW <dst> <src>
    CMPW <a> <b>
    SEXTW <dst> <trit_addr>
    NOP
    HALT

Аргументы разделяются пробелами или запятыми. Комментарии начинаются с '#'.
"""

from .core import (
    OP_HALT, OP_LOAD, OP_STORE, OP_ADD,
    OP_SUB, OP_CMP, OP_JUMP, OP_JZ, OP_JNZ,
    OP_JPOS, OP_JNEG, OP_NOP,
    OP_LOAD_CONST_ZERO, OP_LOAD_CONST_ONE, OP_LOAD_CONST_NEG,
    OP_LOADI, OP_STOREI,
    OP_LOADW_CONST, OP_ADDW, OP_CMPW, OP_SEXTW,
    OP_MIN, OP_MAX, OP_CONS, OP_OUT,
    OP_DOT_PROD,
)

MNEMONICS = {
    "LOAD": OP_LOAD,
    "STORE": OP_STORE,
    "ADD": OP_ADD,
    "SUB": OP_SUB,
    "CMP": OP_CMP,
    "JUMP": OP_JUMP,
    "JZ": OP_JZ,
    "JNZ": OP_JNZ,
    "JPOS": OP_JPOS,
    "JNEG": OP_JNEG,
    "NOP": OP_NOP,
    "HALT": OP_HALT,
    "LOAD_CONST_ZERO": OP_LOAD_CONST_ZERO,
    "LOAD_CONST_ONE": OP_LOAD_CONST_ONE,
    "LOAD_CONST_NEG": OP_LOAD_CONST_NEG,
    "LOADI": OP_LOADI,
    "STOREI": OP_STOREI,
    "LOADW_CONST": OP_LOADW_CONST,
    "ADDW": OP_ADDW,
    "CMPW": OP_CMPW,
    "SEXTW": OP_SEXTW,
    "MIN": OP_MIN,
    "MAX": OP_MAX,
    "CONS": OP_CONS,
    "OUT": OP_OUT,
    "DOT_PROD": OP_DOT_PROD,
}

NO_ARG_OPS = {OP_HALT, OP_NOP, OP_OUT}
TWO_ARG_OPS = {OP_LOADW_CONST, OP_ADDW, OP_CMPW, OP_SEXTW}
THREE_ARG_OPS = {OP_DOT_PROD}


def assemble(source: str) -> list:
    """Собрать программу из текста (двухпроходный ассемблер)."""
    labels = {}
    instructions = []  # (op, [raw_args], line_no)

    for line_no, raw_line in enumerate(source.splitlines(), start=1):
        line = raw_line.split("#")[0].strip()
        if not line:
            continue

        if line.endswith(":"):
            label_name = line[:-1].strip().upper()
            if label_name in labels:
                raise ValueError(f"Line {line_no}: duplicate label '{label_name}'")
            labels[label_name] = len(instructions)
            continue

        parts = line.replace(",", " ").split()
        mnemonic = parts[0].upper()

        if mnemonic not in MNEMONICS:
            raise ValueError(f"Line {line_no}: unknown mnemonic '{parts[0]}'")

        op = MNEMONICS[mnemonic]
        raw_args = parts[1:]

        if op in NO_ARG_OPS:
            if raw_args:
                raise ValueError(f"Line {line_no}: '{mnemonic}' takes no arguments")
        elif op in TWO_ARG_OPS:
            if len(raw_args) != 2:
                raise ValueError(f"Line {line_no}: '{mnemonic}' requires two arguments")
        elif op in THREE_ARG_OPS:
            if len(raw_args) != 3:
                raise ValueError(f"Line {line_no}: '{mnemonic}' requires three arguments")
        else:
            if len(raw_args) != 1:
                raise ValueError(f"Line {line_no}: '{mnemonic}' requires an address")

        instructions.append((op, raw_args, line_no))

    program = []
    for op, raw_args, line_no in instructions:
        resolved = []
        for raw in raw_args:
            key = raw.upper()
            if key in labels:
                resolved.append(labels[key])
                continue
            try:
                resolved.append(int(raw))
            except ValueError:
                raise ValueError(
                    f"Line {line_no}: unresolved label or invalid address '{raw}'"
                )
        program.append((op, *resolved))

    return program
