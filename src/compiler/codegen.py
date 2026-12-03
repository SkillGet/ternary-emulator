"""Генератор троичного ассемблера из AST TRLang."""
from .parser import (
    Program, Declaration, Assignment, Literal, Variable, BinaryOp,
    IfStatement, ForLoop
)


class CodeGenerator:
    """Преобразует AST TRLang в список инструкций для Core."""

    def __init__(self):
        self.instructions = []      # [(op, arg?), ...]
        self.var_map = {}           # имя переменной → адрес в памяти
        self.next_addr = 20         # начинаем данные с адреса 20
        self.label_counter = 0
        self.temp_stack = []        # временные значения для выражений

    def new_label(self) -> str:
        self.label_counter += 1
        return f"L{self.label_counter}"

    def alloc_var(self, name: str) -> int:
        if name not in self.var_map:
            self.var_map[name] = self.next_addr
            self.next_addr += 1
        return self.var_map[name]

    def emit(self, *instr):
        self.instructions.append(instr)

    def gen(self, program: Program) -> list:
        """Главная точка входа: AST → список инструкций."""
        
        # Обработка деклараций
        for decl in program.declarations:
            addr = self.alloc_var(decl.name)
            if decl.init is not None:
                self.gen_expr(decl.init)
                self.emit(("STORE", addr))

        # Генерация тела программы
        for stmt in program.statements:
            self.gen_stmt(stmt)

        self.emit(("HALT",))
        return self.instructions, self.var_map

    def gen_stmt(self, stmt):
        if isinstance(stmt, Assignment):
            self.gen_assignment(stmt)
        elif isinstance(stmt, IfStatement):
            self.gen_if(stmt)
        elif isinstance(stmt, ForLoop):
            self.gen_for(stmt)

    def gen_assignment(self, assign: Assignment):
        target_addr = self.resolve_addr(assign.target)
        self.gen_expr(assign.expr)
        self.emit(("STORE", target_addr))

    def resolve_addr(self, var: Variable) -> int:
        base = self.alloc_var(var.name)
        if var.index is None:
            return base
        # Индексированный доступ: arr[i]
        if isinstance(var.index, Literal):
            return base + var.index.value
        raise NotImplementedError("Dynamic array indexing not yet supported")

    def gen_expr(self, expr):
        if isinstance(expr, Literal):
            self.emit(("LOAD_CONST", expr.value))
        elif isinstance(expr, Variable):
            addr = self.resolve_addr(expr)
            self.emit(("LOAD", addr))
        elif isinstance(expr, BinaryOp):
            self.gen_binary_op(expr)

    def gen_binary_op(self, op: BinaryOp):
        if op.op in ('+', '-'):
            self.gen_expr(op.left)
            self.gen_expr(op.right)
            if op.op == '+':
                self.emit(("ADD_TEMP",))
            else:
                self.emit(("SUB_TEMP",))
        elif op.op in ('<', '>', '==', '!=', '<=', '>='):
            self.gen_expr(op.left)
            self.gen_expr(op.right)
            self.emit(("CMP_TEMP",))

    def gen_if(self, stmt: IfStatement):
        skip_label = self.new_label()
        end_label = self.new_label()

        # Генерация условия
        self.gen_expr(stmt.condition)
        self.emit(("JZ", skip_label))

        # Then-блок
        for s in stmt.then_block:
            self.gen_stmt(s)
        self.emit(("JUMP", end_label))

        # Else-блок (если есть)
        self.emit((skip_label,))
        for s in stmt.else_block:
            self.gen_stmt(s)

        self.emit((end_label,))

    def gen_for(self, stmt: ForLoop):
        loop_start = self.new_label()
        loop_end = self.new_label()

        # Инициализация счётчика
        counter_addr = self.alloc_var(stmt.var_name)
        self.emit(("LOAD_CONST", stmt.start))
        self.emit(("STORE", counter_addr))

        # Метка начала цикла
        self.emit((loop_start,))

        # Проверка условия i <= end
        self.emit(("LOAD", counter_addr))
        self.emit(("LOAD_CONST", stmt.end))
        self.emit(("CMP_TEMP",))
        self.emit(("JPOS", loop_end))  # если i > end, выходим

        # Тело цикла
        for s in stmt.body:
            self.gen_stmt(s)

        # Инкремент счётчика
        self.emit(("LOAD", counter_addr))
        self.emit(("LOAD_CONST", 1))
        self.emit(("ADD_TEMP",))
        self.emit(("STORE", counter_addr))

        # Переход к началу цикла
        self.emit(("JUMP", loop_start))

        # Метка конца цикла
        self.emit((loop_end,))


def compile_to_asm(source: str) -> tuple[list, dict]:
    from .parser import parse
    ast = parse(source)
    cg = CodeGenerator()
    return cg.gen(ast)
