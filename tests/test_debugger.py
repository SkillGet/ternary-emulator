"""Тесты терминального отладчика."""
import unittest
from src.ternary.trit import Trit
from src.ternary.memory import Memory
from src.ternary.core import Core, OP_HALT, OP_LOAD_CONST_ONE, OP_OUT
from src.debugger import Debugger


class TestDebugger(unittest.TestCase):
    def setUp(self):
        self.mem = Memory(20)
        self.core = Core(self.mem)

    def test_step_advances_pc(self):
        prog = [(OP_LOAD_CONST_ONE,), (OP_OUT,), (OP_HALT,)]
        self.core.load_program(prog)
        dbg = Debugger(self.core)
        self.assertEqual(dbg.state()["pc"], 0)
        dbg.step()
        self.assertEqual(dbg.state()["pc"], 1)
        self.assertEqual(dbg.steps, 1)

    def test_trace_records_pc_history(self):
        prog = [(OP_LOAD_CONST_ONE,), (OP_OUT,), (OP_HALT,)]
        self.core.load_program(prog)
        dbg = Debugger(self.core)
        dbg.run()
        pcs = [pc for _, pc in dbg.trace]
        self.assertEqual(pcs, [0, 1, 2])  # HALT тоже выполненная инструкция

    def test_breakpoint_stops_execution(self):
        prog = [(OP_LOAD_CONST_ONE,), (OP_OUT,), (OP_LOAD_CONST_ONE,), (OP_HALT,)]
        self.core.load_program(prog)
        dbg = Debugger(self.core)
        dbg.set_breakpoint(2)  # останов перед второй LOAD_CONST_ONE
        dbg.run()
        self.assertEqual(dbg.state()["pc"], 2)
        # OUT уже сработал, один символ в буфере
        self.assertEqual(len(self.core.output), 1)

    def test_run_stops_on_halt(self):
        prog = [(OP_LOAD_CONST_ONE,), (OP_HALT,)]
        self.core.load_program(prog)
        dbg = Debugger(self.core)
        dbg.run()
        self.assertEqual(dbg.steps, 2)  # LOAD + HALT

    def test_clear_breakpoints(self):
        prog = [(OP_LOAD_CONST_ONE,), (OP_OUT,), (OP_LOAD_CONST_ONE,), (OP_HALT,)]
        self.core.load_program(prog)
        dbg = Debugger(self.core)
        dbg.set_breakpoint(2)
        dbg.clear_breakpoints()
        dbg.run()
        self.assertEqual(dbg.state()["pc"], 4)  # программа дошла до конца


if __name__ == "__main__":
    unittest.main()
