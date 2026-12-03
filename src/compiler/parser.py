"""Парсер TRLang → AST."""
from dataclasses import dataclass, field
from typing import List, Optional, Union


# === Узлы AST ===

@dataclass
class Literal:
    value: int
    type: str = "word"  # "trit" или "word"


@dataclass
class Variable:
    name: str
    index: Optional['Expr'] = None  # для массивов: arr[i]


@dataclass
class BinaryOp:
    op: str  # "+", "-", "<", ">", "==", "!=", "<=", ">="
    left: 'Expr'
    right: 'Expr'


# Объединённый тип выражений
Expr = Union[Literal, Variable, BinaryOp]


@dataclass
class Assignment:
    target: Variable
    expr: Expr


@dataclass
class Declaration:
    name: str
    dtype: str = "word"  # "trit" или "word"
    array_size: Optional[int] = None
    init: Optional[Expr] = None


@dataclass
class IfStatement:
    condition: Expr
    then_block: List['Stmt']
    else_block: List['Stmt'] = field(default_factory=list)


@dataclass
class ForLoop:
    var_name: str
    start: int
    end: int
    body: List['Stmt']


Stmt = Union[Assignment, IfStatement, ForLoop]


@dataclass
class Program:
    declarations: List[Declaration]
    statements: List[Stmt]


# === Токенизация ===

KEYWORDS = {'var', 'if', 'else', 'for', 'to', 'do', 'trit', 'word'}
OPERATORS = {':=', '==', '!=', '<=', '>=', '+', '-', '<', '>'}
PUNCTUATION = {'{', '}', '(', ')', '[', ']', ';', ':', '='}


def tokenize(source: str) -> List[tuple]:
    """Разбить исходник на токены (type, value)."""
    tokens = []
    i = 0
    n = len(source)

    while i < n:
        ch = source[i]

        # Пропуск пробелов
        if ch.isspace():
            i += 1
            continue

        # Однострочный комментарий //
        if ch == '/' and i + 1 < n and source[i+1] == '/':
            while i < n and source[i] != '\n':
                i += 1
            continue

        # Многострочный комментарий /* ... */
        if ch == '/' and i + 1 < n and source[i+1] == '*':
            i += 2
            while i + 1 < n and not (source[i] == '*' and source[i+1] == '/'):
                i += 1
            i += 2
            continue

        # Идентификаторы и ключевые слова
        if ch.isalpha() or ch == '_':
            j = i
            while j < n and (source[j].isalnum() or source[j] == '_'):
                j += 1
            word = source[i:j]
            tok_type = 'keyword' if word in KEYWORDS else 'ident'
            tokens.append((tok_type, word))
            i = j
            continue

        # Числа (включая отрицательные литералы вида -1, +1)
        if ch.isdigit() or (ch in '+-' and i + 1 < n and source[i+1].isdigit()):
            j = i
            if source[j] in '+-':
                j += 1
            while j < n and source[j].isdigit():
                j += 1
            tokens.append(('number', int(source[i:j])))
            i = j
            continue

        # Двухсимвольные операторы
        two_char = source[i:i+2]
        if two_char in OPERATORS:
            tokens.append(('operator', two_char))
            i += 2
            continue

        # Односимвольные операторы
        if ch in OPERATORS:
            tokens.append(('operator', ch))
            i += 1
            continue

        # Пунктуация
        if ch in PUNCTUATION:
            tokens.append(('punct', ch))
            i += 1
            continue

        raise SyntaxError(f"Unexpected character at position {i}: '{ch}'")

    return tokens


# === Парсер рекурсивного спуска ===

class Parser:
    def __init__(self, tokens: List[tuple]):
        self.tokens = tokens
        self.pos = 0

    def peek(self) -> Optional[tuple]:
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def consume(self, expected_type=None, expected_value=None) -> tuple:
        tok = self.peek()
        if tok is None:
            raise SyntaxError(
                f"Unexpected end of input, expected {expected_value or expected_type}"
            )
        ttype, tval = tok
        if expected_type and ttype != expected_type:
            raise SyntaxError(
                f"Expected token type '{expected_type}', got '{ttype}' ({tval})"
            )
        if expected_value and tval != expected_value:
            raise SyntaxError(
                f"Expected '{expected_value}', got '{tval}'"
            )
        self.pos += 1
        return tok

    def match(self, ttype: str, tval: str) -> bool:
        tok = self.peek()
        return tok is not None and tok[0] == ttype and tok[1] == tval

    def parse_program(self) -> Program:
        declarations = []
        statements = []

        while self.peek() is not None:
            if self.match('keyword', 'var'):
                declarations.extend(self.parse_declarations())
            else:
                stmt = self.parse_statement()
                if stmt is not None:
                    statements.append(stmt)

        return Program(declarations=declarations, statements=statements)

    def parse_declarations(self) -> List[Declaration]:
        """var name[:type][=expr];"""
        decls = []
        self.consume('keyword', 'var')

        while True:
            name_tok = self.consume('ident')
            name = name_tok[1]

            # Массив? var arr[5]
            array_size = None
            if self.match('punct', '['):
                self.consume('punct', '[')
                size_tok = self.consume('number')
                array_size = size_tok[1]
                self.consume('punct', ']')

            # Тип?
            dtype = "word"
            if self.match('punct', ':'):
                self.consume('punct', ':')
                type_tok = self.consume('keyword')
                dtype = type_tok[1]

            # Инициализация?
            init = None
            if self.match('punct', '='):
                self.consume('punct', '=')
                init = self.parse_expression()

            self.consume('punct', ';')

            if array_size is not None:
                # Создаём отдельные объявления для каждого элемента массива
                for idx in range(array_size):
                    decls.append(Declaration(
                        name=f"{name}[{idx}]",
                        dtype=dtype,
                        init=init,
                    ))
            else:
                decls.append(Declaration(name=name, dtype=dtype, init=init))

            # Ещё одна переменная через запятую?
            if self.match('punct', ','):
                self.consume('punct', ',')
                continue
            break

        return decls

    def parse_statement(self) -> Optional[Stmt]:
        tok = self.peek()
        if tok is None:
            return None

        if tok[1] == 'if':
            return self.parse_if()
        if tok[1] == 'for':
            return self.parse_for()

        # Присваивание
        return self.parse_assignment()

    def parse_assignment(self) -> Assignment:
        target = self.parse_lvalue()
        self.consume('operator', ':=')
        expr = self.parse_expression()
        self.consume('punct', ';')
        return Assignment(target=target, expr=expr)

    def parse_lvalue(self) -> Variable:
        name_tok = self.consume('ident')
        name = name_tok[1]

        # Индексированный доступ?
        if self.match('punct', '['):
            self.consume('punct', '[')
            idx_expr = self.parse_expression()
            self.consume('punct', ']')
            return Variable(name=name, index=idx_expr)

        return Variable(name=name)

    def parse_expression(self) -> Expr:
        return self.parse_comparison()

    def parse_comparison(self) -> Expr:
        left = self.parse_additive()

        comp_ops = {'<', '>', '==', '!=', '<=', '>='}
        while self.peek() and self.peek()[0] == 'operator' and self.peek()[1] in comp_ops:
            op_tok = self.consume('operator')
            right = self.parse_additive()
            left = BinaryOp(op=op_tok[1], left=left, right=right)

        return left

    def parse_additive(self) -> Expr:
        left = self.parse_primary()

        while self.peek() and self.peek()[0] == 'operator' and self.peek()[1] in ('+', '-'):
            op_tok = self.consume('operator')
            right = self.parse_primary()
            left = BinaryOp(op=op_tok[1], left=left, right=right)

        return left

    def parse_primary(self) -> Expr:
        tok = self.peek()
        if tok is None:
            raise SyntaxError("Unexpected end of expression")

        if tok[0] == 'number':
            self.consume()
            return Literal(value=tok[1])

        if tok[0] == 'ident':
            return self.parse_lvalue()

        if tok[1] == '(':
            self.consume('punct', '(')
            expr = self.parse_expression()
            self.consume('punct', ')')
            return expr

        raise SyntaxError(f"Unexpected token in expression: {tok}")

    def parse_if(self) -> IfStatement:
        self.consume('keyword', 'if')
        self.consume('punct', '(')
        cond = self.parse_expression()
        self.consume('punct', ')')
        self.consume('punct', '{')
        then_block = self.parse_block()
        self.consume('punct', '}')

        else_block = []
        if self.match('keyword', 'else'):
            self.consume('keyword', 'else')
            self.consume('punct', '{')
            else_block = self.parse_block()
            self.consume('punct', '}')

        return IfStatement(condition=cond, then_block=then_block, else_block=else_block)

    def parse_for(self) -> ForLoop:
        self.consume('keyword', 'for')
        var_name = self.consume('ident')[1]
        self.consume('operator', ':=')
        start = self.consume('number')[1]
        self.consume('keyword', 'to')
        end = self.consume('number')[1]
        self.consume('keyword', 'do')
        self.consume('punct', '{')
        body = self.parse_block()
        self.consume('punct', '}')

        return ForLoop(var_name=var_name, start=start, end=end, body=body)

    def parse_block(self) -> List[Stmt]:
        block = []
        while self.peek() and not self.match('punct', '}'):
            if self.match('keyword', 'var'):
                # Локальные объявления внутри блока — игнорируем для MVP
                self.parse_declarations()
            else:
                stmt = self.parse_statement()
                if stmt is not None:
                    block.append(stmt)
        return block


def parse(source: str) -> Program:
    """Точка входа: исходный код TRLang → AST Program."""
    tokens = tokenize(source)
    parser = Parser(tokens)
    return parser.parse_program()
