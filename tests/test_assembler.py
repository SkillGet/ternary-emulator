import unittest
from src.ternary.assembler import assemble
from src.ternary.core import OP_HALT, OP_LOAD, OP_STORE, OP_ADD


class TestAssembler(unittest.TestCase):
    def test_basic_program(self):
        source = """
LOAD 5
ADD 6
STORE 7
HALT
"""
        program = assemble(source)
        self.assertEqual(program, [
            (OP_LOAD, 5),
            (OP_ADD, 6),
            (OP_STORE, 7),
            (OP_HALT,),
        ])

    def test_comments_and_empty_lines(self):
        source = """
# Это комментарий
LOAD 1   # Комментарий в строке

HALT     # Стоп
"""
        program = assemble(source)
        self.assertEqual(program, [(OP_LOAD, 1), (OP_HALT,)])

    def test_case_insensitive_mnemonics(self):
        source = "load 3\nhalt"
        program = assemble(source)
        self.assertEqual(program, [(OP_LOAD, 3), (OP_HALT,)])

    def test_unknown_mnemonic_raises(self):
        with self.assertRaises(ValueError) as ctx:
            assemble("FOOBAR 5")
        self.assertIn("unknown mnemonic", str(ctx.exception))

    def test_missing_address_raises(self):
        with self.assertRaises(ValueError) as ctx:
            assemble("LOAD")
        self.assertIn("requires an address", str(ctx.exception))

    def test_invalid_address_raises(self):
        with self.assertRaises(ValueError) as ctx:
            assemble("LOAD abc")
        self.assertIn("invalid address", str(ctx.exception))

    def test_halt_without_argument(self):
        program = assemble("HALT")
        self.assertEqual(program, [(OP_HALT,)])


if __name__ == "__main__":
    unittest.main()
