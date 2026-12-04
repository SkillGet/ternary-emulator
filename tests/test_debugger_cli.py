"""Тесты CLI-оболочки отладчика."""
import unittest
from src.ternary.memory import Memory
from src.ternary.core import (
    Core, OP_HALT, OP_STORE, OP_LOAD_CONST_ONE, OP_OUT,
)
from src.debugger import Debugger
from src.cli_debugger import run_session, format_state


class TestDebuggerCli(unittest.TestCase):
    def _make(self, prog):
        mem = Memory(20)
        core = Core(mem)
        core.load_program(prog)
        return Debugger(core), mem

    def test_session_step_and_regs(self):
        dbg, mem = self._make([(OP_LOAD_CONST_ONE,), (OP_OUT,), (OP_HALT,)])
        lines = []
        run_session(dbg, ["s", "r", "q"], out=lines.append)
        self.assertTrue(any("pc=1" in line for line in lines))

    def test_session_breakpoint_and_mem(self):
        dbg, mem = self._make([(OP_LOAD_CONST_ONE,), (OP_STORE, 5), (OP_HALT,)])
        lines = []
        run_session(dbg, ["b 2", "c", "m 5 6", "q"], out=lines.append)
        self.assertTrue(any("mem[5:6] = +" in line for line in lines))

    def test_resume_from_breakpoint(self):
        prog = [
            (OP_LOAD_CONST_ONE,), (OP_OUT,),
            (OP_LOAD_CONST_ONE,), (OP_OUT,),
            (OP_HALT,),
        ]
        dbg, mem = self._make(prog)
        dbg.set_breakpoint(1)
        dbg.run()
        self.assertEqual(dbg.state()["pc"], 1)
        dbg.run()  # шаг через брейкпоинт и выполнение до HALT
        self.assertEqual(dbg.state()["pc"], 5)
        self.assertEqual(len(dbg.core.output), 2)


if __name__ == "__main__":
    unittest.main()
