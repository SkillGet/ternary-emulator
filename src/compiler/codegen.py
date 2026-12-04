"""Генератор кода: AST TRLang -> инструкции Core.

Модель памяти:
- трит-переменные и элементы массивов: 1 ячейка;
- word-переменные, счётчики циклов, служебные слоты: 4 ячейки (±40);
- служебные слоты: addr_slot (адрес для arr[i]), tmp_word/tmp_word2,
  trit_tmp, one_slot.

Метки испускаются как маркеры ("LABEL", name) и разрешаются
двухпроходным методом в _resolve_labels().
"""
from .parser import (
    Program, Declaration, Assignment, Literal, Variable, BinaryOp,
    IfStatement, ForLoop,
)

WORD_SIZE = 4
COMPARE_OPS = {'<', '>', '==', '!=', '<=', '>='}


class CodeGenerator:
    def __init__(self):
        self.instructions = []
        self.var_map = {}
        self.var_kind = {}
        self.next_addr = 20
        self.label_counter = 0
        self._addr_slot = None
        self._tmp_word = None
        self._tmp_word2 = None
        self._trit_tmp = None
        self._one_slot = None

    # --- аллокация ---
    def alloc_trit(self, name):
        if name not in self.var_map:
            self.var_map[name] = self.next_addr
            self.var_kind[name] = 'trit'
            self.next_addr += 1
        return self.var_map[name]

    def alloc_word(self, name):
        if name not in self.var_map:
            self.var_map[name] = self.next_addr
            self.var_kind[name] = 'word'
            self.next_addr += WORD_SIZE
        return self.var_map[name]

    def addr_slot(self):
        if self._addr_slot is None:
            self._addr_slot = self.next_addr
            self.next_addr += WORD_SIZE
        return self._addr_slot

    def tmp_word(self):
        if self._tmp_word is None:
            self._tmp_word = self.next_addr
            self.next_addr += WORD_SIZE
        return self._tmp_word

    def tmp_word2(self):
        if self._tmp_word2 is None:
            self._tmp_word2 = self.next_addr
            self.next_addr += WORD_SIZE
        return self._tmp_word2

    def trit_tmp(self):
        if self._trit_tmp is None:
            self._trit_tmp = self.next_addr
            self.next_addr += 1
        return self._trit_tmp

    def one_slot(self):
        if self._one_slot is None:
            self._one_slot = self.next_addr
            self.next_addr += WORD_SIZE
        return self._one_slot

    def new_label(self):
        self.label_counter += 1
        return f"L{self.label_counter}"

    def emit(self, instr):
        self.instructions.append(instr)

    # --- точка входа ---
    def gen(self, program: Program):
        for decl in program.declarations:
            if decl.dtype == 'word':
                addr = self.alloc_word(decl.name)
                if decl.init is not None:
                    self.gen_expr_word(decl.init, addr)
            else:
                addr = self.alloc_trit(decl.name)
                if decl.init is not None:
                    self.gen_expr_trit(decl.init)
                    self.emit(("STORE", addr))

        # Инициализация служебной константы 1 (для инкрементов)
        self.emit(("LOADW_CONST", self.one_slot(), 1))

        for stmt in program.statements:
            self.gen_stmt(stmt)

        self.emit(("HALT",))
        return self._resolve_labels(), self.var_map

    def _resolve_labels(self):
        """Двухпроходное разрешение меток внутри codegen."""
        index = {}
        for i, instr in enumerate(self.instructions):
            if instr[0] == "LABEL":
                index[instr[1]] = len(index) * 0 + sum(
                    1 for x in self.instructions[:i] if x[0] != "LABEL"
                )
        out = []
        for instr in self.instructions:
            if instr[0] == "LABEL":
                continue
            resolved = []
            for arg in instr[1:]:
                if isinstance(arg, str):
                    if arg not in index:
                        raise ValueError(f"Unresolved label: {arg}")
                    resolved.append(index[arg])
                else:
                    resolved.append(arg)
            out.append((instr[0], *resolved))
        return out

    # --- операторы ---
    def gen_stmt(self, stmt):
        if isinstance(stmt, Assignment):
            self.gen_assignment(stmt)
        elif isinstance(stmt, IfStatement):
            self.gen_if(stmt)
        elif isinstance(stmt, ForLoop):
            self.gen_for(stmt)

    def gen_assignment(self, assign):
        target = assign.target
        if self.is_dynamic(target):
            # arr[i] := expr (trit)
            self.gen_expr_trit(assign.expr)
            self.emit(("STORE", self.trit_tmp()))
            self.load_addr_slot(target)
            self.emit(("LOAD", self.trit_tmp()))
            self.emit(("STOREI", self.addr_slot()))
            return
        base, kind = self.resolve_var(target)
        if kind == 'word':
            self.gen_expr_word(assign.expr, self.tmp_word())
            self.emit(("LOADW_CONST", base, 0))
            self.emit(("ADDW", base, self.tmp_word()))
        else:
            self.gen_expr_trit(assign.expr)
            self.emit(("STORE", base))

    def gen_if(self, stmt):
        self.gen_condition(stmt.condition)
        skip = self.new_label()
        end = self.new_label()
        op = stmt.condition.op
        if op == '==':
            self.emit(("JNZ", skip))
        elif op == '!=':
            self.emit(("JZ", skip))
        elif op == '<':
            self.emit(("JZ", skip))
            self.emit(("JPOS", skip))
        elif op == '>':
            self.emit(("JZ", skip))
            self.emit(("JNEG", skip))
        elif op == '<=':
            self.emit(("JPOS", skip))
        elif op == '>=':
            self.emit(("JNEG", skip))
        for s in stmt.then_block:
            self.gen_stmt(s)
        if stmt.else_block:
            self.emit(("JUMP", end))
            self.emit(("LABEL", skip))
            for s in stmt.else_block:
                self.gen_stmt(s)
            self.emit(("LABEL", end))
        else:
            self.emit(("LABEL", skip))

    def gen_for(self, stmt):
        i_slot = self.alloc_word(stmt.var_name)
        end_slot = self.next_addr
        self.next_addr += WORD_SIZE
        start = self.new_label()
        end = self.new_label()

        self.emit(("LOADW_CONST", i_slot, stmt.start))
        self.emit(("LOADW_CONST", end_slot, stmt.end))
        self.emit(("LABEL", start))
        self.emit(("CMPW", i_slot, end_slot))
        self.emit(("JPOS", end))
        for s in stmt.body:
            self.gen_stmt(s)
        self.emit(("ADDW", i_slot, self.one_slot()))
        self.emit(("JUMP", start))
        self.emit(("LABEL", end))

    # --- условия ---
    def gen_condition(self, expr):
        if not isinstance(expr, BinaryOp) or expr.op not in COMPARE_OPS:
            raise NotImplementedError("Only comparisons supported in conditions")
        self.gen_expr_word(expr.left, self.tmp_word())
        self.gen_expr_word(expr.right, self.tmp_word2())
        self.emit(("CMPW", self.tmp_word(), self.tmp_word2()))

    # --- выражения ---
    def is_dynamic(self, var):
        return var.index is not None and not isinstance(var.index, Literal)

    def resolve_var(self, var):
        if var.index is None:
            if var.name in self.var_map:
                return self.var_map[var.name], self.var_kind[var.name]
            return self.alloc_trit(var.name), 'trit'
        key = f"{var.name}[{var.index.value}]"
        if key in self.var_map:
            return self.var_map[key], 'trit'
        return self.alloc_trit(key), 'trit'

    def load_addr_slot(self, var):
        """addr_slot = base(arr) + index (word)."""
        base = self.var_map.get(f"{var.name}[0]")
        if base is None:
            base = self.alloc_trit(f"{var.name}[0]")
        self.emit(("LOADW_CONST", self.addr_slot(), base))
        self.gen_expr_word(var.index, self.tmp_word2())
        self.emit(("ADDW", self.addr_slot(), self.tmp_word2()))

    def gen_expr_word(self, expr, slot):
        """Вычислить выражение, результат — слово в slot."""
        if isinstance(expr, Literal):
            self.emit(("LOADW_CONST", slot, expr.value))
        elif isinstance(expr, Variable):
            if self.is_dynamic(expr):
                self.load_addr_slot(expr)
                self.emit(("LOADI", self.addr_slot()))
                self.emit(("STORE", self.trit_tmp()))
                self.emit(("SEXTW", slot, self.trit_tmp()))
            else:
                base, kind = self.resolve_var(expr)
                if kind == 'word':
                    self.emit(("LOADW_CONST", slot, 0))
                    self.emit(("ADDW", slot, base))
                else:
                    self.emit(("SEXTW", slot, base))
        elif isinstance(expr, BinaryOp):
            if expr.op == '+':
                self.gen_expr_word(expr.left, slot)
                self.gen_expr_word(expr.right, self.tmp_word2())
                self.emit(("ADDW", slot, self.tmp_word2()))
            else:
                raise NotImplementedError(f"Word op '{expr.op}' not supported")
        else:
            raise NotImplementedError(f"Cannot codegen {expr} in word context")

    def gen_expr_trit(self, expr):
        """Вычислить выражение, результат — трит в ACC."""
        if isinstance(expr, Literal):
            if expr.value == 0:
                self.emit(("LOAD_CONST_ZERO",))
            elif expr.value == 1:
                self.emit(("LOAD_CONST_ONE",))
            elif expr.value == -1:
                self.emit(("LOAD_CONST_NEG",))
            else:
                raise NotImplementedError("Trit literal out of range [-1, 1]")
        elif isinstance(expr, Variable):
            if self.is_dynamic(expr):
                self.load_addr_slot(expr)
                self.emit(("LOADI", self.addr_slot()))
            else:
                base, kind = self.resolve_var(expr)
                if kind == 'word':
                    raise NotImplementedError("Word var in trit context")
                self.emit(("LOAD", base))
        elif isinstance(expr, BinaryOp):
            if expr.op in ('+', '-'):
                self.gen_expr_trit(expr.left)
                self.emit(("STORE", self.trit_tmp()))
                self.gen_expr_trit(expr.right)
                if expr.op == '+':
                    self.emit(("ADD", self.trit_tmp()))
                else:
                    self.emit(("SUB", self.trit_tmp()))
            else:
                raise NotImplementedError("Comparison in trit context")
        else:
            raise NotImplementedError(f"Cannot codegen {expr} in trit context")


def compile_to_asm(source: str):
    from .parser import parse
    ast = parse(source)
    cg = CodeGenerator()
    return cg.gen(ast)
