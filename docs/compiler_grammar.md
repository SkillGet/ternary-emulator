# Грамматика языка TRLang (Ternary Research Language)

Простой императивный язык для демонстрации работы троичного процессора.

## Типы данных
- `trit`: одиночный трит {-1, 0, +1}
- `word`: многобитное слово (3–5 тритов, диапазон ±40)

## Синтаксис

### Объявление переменных
```trl
var a : trit;
var b : word;
var counter : word = 5;
```

### Присваивание
```trl
a := +1;      // литералы: -1, 0, +1 или -, 0, +
b := 10;      // целочисленные литералы для слов
counter := counter + 1;
```

### Арифметика
```trl
x := y + z;   // сложение
x := y - z;   // вычитание
```

### Условия
```trl
if (a < b) {
    x := 1;
} else {
    x := 0;
}

// Операторы сравнения: <, >, ==, !=, <=, >=
```

### Циклы (ограниченные)
```trl
for i := 0 to 4 do {
    sum := sum + arr[i];
}
```

### Комментарии
```trl
// Однострочный комментарий
/* Многострочный
   комментарий */
```

## Пример программы: сумма массива
```trl
var arr[5] : trit;
arr[0] := -1;
arr[1] := 0;
arr[2] := 1;
arr[3] := -1;
arr[4] := 1;

var sum : word = 0;

for i := 0 to 4 do {
    sum := sum + arr[i];
}
```

Ожидается результат: `sum = 0` (потому что -1+0+1-1+1 = 0)

## БNF-грамматика (формальное описание)

```bnf
program     ::= declaration* statement*
declaration ::= "var" IDENTIFIER (":" TYPE)? ("=" expr)? ";"
statement   ::= assignment | if_stmt | for_stmt
assignment  ::= lvalue ":=" expr ";"
lvalue      ::= IDENTIFIER ("[" expr "]")?
expr        ::= comparison
comparison  ::= additive (COMP_OP additive)*
additive    ::= primary (("+" | "-") primary)*
primary     ::= NUMBER | IDENTIFIER | "(" expr ")"
if_stmt     ::= "if" "(" expr ")" "{" statement* "}" ("else" "{" statement* "}")?
for_stmt    ::= "for" IDENTIFIER ":=" NUMBER "to" NUMBER "do" "{" statement* "}"
TYPE        ::= "trit" | "word"
COMP_OP     ::= "<" | ">" | "==" | "!=" | "<=" | ">="
NUMBER      ::= [+-]? DIGIT+
IDENTIFIER  ::= LETTER (LETTER | DIGIT | "_")*
```

## Версия и статус
- **Версия:** 0.1 (draft)
- **Дата:** 2026-12-03
- **Автор:** SkillGet Project
- **Статус:** спецификация утверждена для реализации парсера
