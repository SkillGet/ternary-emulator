"""Тесты парсера TRLang."""
import unittest
from src.compiler.parser import (
    parse, tokenize, Literal, Variable, BinaryOp,
    Assignment, Declaration, IfStatement, ForLoop, Program,
)


class TestTokenizer(unittest.TestCase):
    def test_simple_tokens(self):
        toks = tokenize("var x : trit;")
        types_vals = [(t[0], t[1]) for t in toks]
        assert ('keyword', 'var') in types_vals
        assert ('ident', 'x') in types_vals
        assert ('punct', ':') in types_vals
        assert ('keyword', 'trit') in types_vals
        assert ('punct', ';') in types_vals

    def test_comments_skipped(self):
        toks = tokenize("// hello\nvar x;")
        # Должно быть только var x ;
        self.assertEqual(len(toks), 3)

    def test_negative_literal(self):
        toks = tokenize("-1")
        self.assertEqual(toks[0], ('number', -1))


class TestParserDeclarations(unittest.TestCase):
    def test_simple_var(self):
        prog = parse("var x : trit;")
        self.assertEqual(len(prog.declarations), 1)
        self.assertEqual(prog.declarations[0].name, "x")
        self.assertEqual(prog.declarations[0].dtype, "trit")

    def test_array_decl(self):
        prog = parse("var arr[3] : trit;")
        # Раскрывается в arr[0], arr[1], arr[2]
        self.assertEqual(len(prog.declarations), 3)
        self.assertEqual(prog.declarations[0].name, "arr[0]")
        self.assertEqual(prog.declarations[2].name, "arr[2]")

    def test_init_value(self):
        prog = parse("var c : word = 5;")
        d = prog.declarations[0]
        self.assertIsInstance(d.init, Literal)
        self.assertEqual(d.init.value, 5)


class TestParserStatements(unittest.TestCase):
    def test_assignment(self):
        prog = parse("var x;\nx := 1;")
        self.assertEqual(len(prog.statements), 1)
        stmt = prog.statements[0]
        self.assertIsInstance(stmt, Assignment)
        self.assertEqual(stmt.target.name, "x")
        self.assertIsInstance(stmt.expr, Literal)

    def test_binary_op(self):
        prog = parse("var a;var b;var c;c := a + b;")
        stmt = prog.statements[-1]
        self.assertIsInstance(stmt.expr, BinaryOp)
        self.assertEqual(stmt.expr.op, "+")

    def test_if_statement(self):
        prog = parse("""
            var x;var y;
            if (x < y) {
                y := 1;
            }
        """)
        self.assertIsInstance(prog.statements[0], IfStatement)

    def test_for_loop(self):
        prog = parse("""
            var s;
            for i := 0 to 4 do {
                s := i;
            }
        """)
        loop = prog.statements[0]
        self.assertIsInstance(loop, ForLoop)
        self.assertEqual(loop.start, 0)
        self.assertEqual(loop.end, 4)
        self.assertEqual(len(loop.body), 1)


class TestFullProgram(unittest.TestCase):
    def test_sum_example(self):
        source = """
            var arr[5] : trit;
            var sum : word = 0;
            for i := 0 to 4 do {
                sum := sum + i;
            }
        """
        prog = parse(source)
        self.assertEqual(len(prog.declarations), 6)  # 5 элементов массива + sum
        self.assertEqual(len(prog.statements), 1)     # один цикл for
        self.assertIsInstance(prog.statements[0], ForLoop)


if __name__ == "__main__":
    unittest.main()
