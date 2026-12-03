"""Генератор троичного ассемблера из AST TRLang (регистровая модель)."""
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
        self.temp_addr = 30         # временная ячейка для промежуточных вычислений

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

    def gen(self, program: Program) -> tuple[list, dict]:
        """Главная точка входа: AST → список инструкций + карта переменных."""
        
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
        """Генерирует код, оставляющий результат выражения в ACC."""
        if isinstance(expr, Literal):
            self._load_literal(expr.value)
        elif isinstance(expr, Variable):
            addr = self.resolve_addr(expr)
            self.emit(("LOAD", addr))
        elif isinstance(expr, BinaryOp):
            self.gen_binary_op(expr)

    def _load_literal(self, value: int):
        """Загрузка константы в ACC (ограничение трита: -1, 0, +1)."""
        if value == 0:
            self.emit(("LOAD_CONST_ZERO",))
        elif value > 0:
            self.emit(("LOAD_CONST_ONE",))
        else:
            self.emit(("LOAD_CONST_NEG",))

    def gen_binary_op(self, op: BinaryOp):
        if op.op in ('+', '-'):
            # Левый операнд → temp
            self.gen_expr(op.left)
            self.emit(("STORE", self.temp_addr))
            # Правый операнд → ACC
            self.gen_expr(op.right)
            # Сложить/вычесть из temp
            if op.op == '+':
                self.emit(("ADD", self.temp_addr))
            else:
                self.emit(("SUB", self.temp_addr))
        elif op.op in ('<', '>', '==', '!=', '<=', '>='):
            # Сравнение устанавливает FLAG
            self.gen_expr(op.left)
            # Сохраняем левый во временную ячейку
            self.emit(("STORE", self.temp_addr))
            self.gen_expr(op.right)
            # Теперь ACC = правый, сравниваем temp < acc
            # CMP работает как: flag = sign(acc - mem[addr])
            # Нам нужно sign(left - right), поэтому инвертируем порядок
            self.emit(("LOAD", self.temp_addr))
            self.emit(("CMP", self._resolve_right_from_acc()))
            # Преобразование операторов сравнения в переходы
            self._emit_comparison_result(op.op)

    def _resolve_right_from_acc(self) -> int:
        """Хак: возвращаем специальный адрес-маркер для правого операнда."""
        # В MVP-версии используем temp_addr+1 как вторую временную ячейку
        return self.temp_addr + 1

    def _emit_comparison_result(self, cmp_op: str):
        """После CMP флаг установлен; преобразуем в булев результат в ACC."""
        # Для MVP: результат сравнения кладём в temp_addr+2 как трит (-1/0/+1)
        result_addr = self.temp_addr + 2
        
        if cmp_op == '==':
            # flag == 0 → true (+1), иначе false (-1)
            self.emit(("JZ", f"_eq_true_{self.label_counter}"))
            self._load_literal(-1)
            self.emit(("STORE", result_addr))
            self.emit(("JUMP", f"_eq_end_{self.label_counter}"))
            self.emit((f"_eq_true_{self.label_counter}",))
            self._load_literal(1)
            self.emit(("STORE", result_addr))
            self.emit((f"_eq_end_{self.label_counter}",))
            self.label_counter += 1
        elif cmp_op == '!=':
            self.emit(("JZ", f"_ne_false_{self.label_counter}"))
            self._load_literal(1)
            self.emit(("STORE", result_addr))
            self.emit(("JUMP", f"_ne_end_{self.label_counter}"))
            self.emit((f"_ne_false_{self.label_counter}",))
            self._load_literal(-1)
            self.emit(("STORE", result_addr))
            self.emit((f"_ne_end_{self.label_counter}",))
            self.label_counter += 1
        elif cmp_op == '>':
            # flag > 0 → true
            self.emit(("JPOS", f"_gt_true_{self.label_counter}"))
            self._load_literal(-1)
            self.emit(("STORE", result_addr))
            self.emit(("JUMP", f"_gt_end_{self.label_counter}"))
            self.emit((f"_gt_true_{self.label_counter}",))
            self._load_literal(1)
            self.emit(("STORE", result_addr))
            self.emit((f"_gt_end_{self.label_counter}",))
            self.label_counter += 1
        elif cmp_op == '<':
            # flag < 0 → true
            self.emit(("JNEG", f"_lt_true_{self.label_counter}"))
            self._load_literal(-1)
            self.emit(("STORE", result_addr))
            self.emit(("JUMP", f"_lt_end_{self.label_counter}"))
            self.emit((f"_lt_true_{self.label_counter}",))
            self._load_literal(1)
            self.emit(("STORE", result_addr))
            self.emit((f"_lt_end_{self.label_counter}",))
            self.label_counter += 1
        else:
            raise NotImplementedError(f"Comparison '{cmp_op}' not yet supported")

        # Загружаем результат сравнения в ACC
        self.emit(("LOAD", result_addr))

    def gen_if(self, stmt: IfStatement):
        skip_label = self.new_label()
        end_label = self.new_label()

        # Генерация условия (результат в ACC как трит)
        self.gen_expr(stmt.condition)
        # Если ACC == 0 (false), прыгаем к else/end
        # Но у нас триты: -1=false, +1=true, 0=unknown
        # Используем JZ как "если ноль или отрицательно"
        self.emit(("STORE", self.temp_addr + 3))  # сохраняем условие
        self.emit(("LOAD", self.temp_addr + 3))
        self.emit(("JZ", skip_label))
        self.emit(("JNEG", skip_label))  # -1 тоже считаем false

        # Then-блок
        for s in stmt.then_block:
            self.gen_stmt(s)
        self.emit(("JUMP", end_label))

        # Else-блок
        self.emit((skip_label,))
        for s in stmt.else_block:
            self.gen_stmt(s)

        self.emit((end_label,))

    def gen_for(self, stmt: ForLoop):
        loop_start = self.new_label()
        loop_cond = self.new_label()
        loop_body = self.new_label()
        loop_inc = self.new_label()
        loop_end = self.new_label()

        # Инициализация счётчика
        counter_addr = self.alloc_var(stmt.var_name)
        self._load_literal(stmt.start)
        self.emit(("STORE", counter_addr))

        # Метка начала цикла
        self.emit((loop_start,))

        # Проверка условия i <= end
        # Упрощённо: если i == end+1, выходим
        self.emit(("LOAD", counter_addr))
        self._load_literal(stmt.end)
        self.emit(("CMP", self.temp_addr + 1))  # temp+1 хранит end
        self.emit(("JPOS", loop_end))  # i > end → выход

        # Тело цикла
        self.emit((loop_body,))
        for s in stmt.body:
            self.gen_stmt(s)

        # Инкремент счётчика
        self.emit((loop_inc,))
        self.emit(("LOAD", counter_addr))
        self._load_literal(1)
        self.emit(("ADD", counter_addr))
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
