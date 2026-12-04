"""CLI-оболочка терминального отладчика.

Команды:
    s        — один шаг
    c        — выполнять до брейкпоинта или HALT
    b N      — поставить брейкпоинт на индексе инструкции N
    r        — показать регистры (pc, acc, flag, steps, output)
    m A B    — дамп памяти [A, B) символами тритов
    q        — выход
"""
from .debugger import Debugger


def format_state(dbg: Debugger) -> str:
    st = dbg.state()
    return (f"pc={st['pc']} acc={st['acc']:+d} flag={st['flag']:+d} "
            f"steps={dbg.steps} out={''.join(st['output'])}")


def run_session(dbg: Debugger, commands, out=print) -> Debugger:
    """Выполнить последовательность команд отладчика.

    commands: итератор строк (список для тестов, stdin для CLI).
    """
    for cmd in commands:
        cmd = cmd.strip()
        if not cmd:
            continue
        parts = cmd.split()
        op = parts[0].lower()

        if op == 'q':
            break
        elif op == 's':
            alive = dbg.step()
            out(f"step -> {format_state(dbg)}" + ("" if alive else " [halted]"))
        elif op == 'c':
            dbg.run()
            out(f"run  -> {format_state(dbg)}")
        elif op == 'b':
            dbg.set_breakpoint(int(parts[1]))
            out(f"breakpoint at {parts[1]}")
        elif op == 'r':
            out(format_state(dbg))
        elif op == 'm':
            a, b = int(parts[1]), int(parts[2])
            cells = [dbg.core.memory.read(i).symbol() for i in range(a, b)]
            out(f"mem[{a}:{b}] = {' '.join(cells)}")
        else:
            out(f"unknown command: {cmd}")
    return dbg


def _stdin_commands():
    while True:
        try:
            yield input("(dbg) ")
        except (EOFError, KeyboardInterrupt):
            return


def main():
    import sys
    from .ternary.memory import Memory
    from .ternary.core import Core
    from .ternary.assembler import assemble

    if len(sys.argv) > 1:
        with open(sys.argv[1]) as f:
            program = assemble(f.read())
    else:
        program = assemble("LOAD_CONST_ONE\nOUT\nHALT")

    mem = Memory(64)
    core = Core(mem)
    core.load_program(program)
    dbg = Debugger(core)
    print("ternary debugger: s=step c=continue b N=break r=regs m A B=mem q=quit")
    run_session(dbg, _stdin_commands())


if __name__ == "__main__":
    main()
