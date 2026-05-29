import re
import os
from dataclasses import dataclass

# лр1
def clean_code(code):

    # проверка незакрытых комментариев
    if code.count("/*") != code.count("*/"):
        print("ОШИБКА ПРЕПРОЦЕССОРА: незакрытый многострочный комментарий")
        return None

    # удаление многострочных комментариев
    code = re.sub(r'/\*.*?\*/', '', code, flags=re.DOTALL)

    # удаление однострочных комментариев
    code = re.sub(r'//.*', '', code)

    # удаление лишних пробелов
    code = re.sub(r'[ \t]+', ' ', code)

    # очистка строк
    lines = [line.strip() for line in code.splitlines()]
    lines = [line for line in lines if line]

    return '\n'.join(lines)


# лр2
KEYWORDS = {
    "include",
    "using",
    "namespace",
    "int",
    "return",
    "void"
}

OPERATORS = {
    "=",
    "<<",
    ">>"
}

SEPARATORS = {
    "<",
    ">",
    ";",
    ",",
    "(",
    ")",
    "{",
    "}",
    "#"
}

BOOLEAN = {
    "true",
    "false"
}


@dataclass
class Token:
    type: str
    value: str


class Lexer:

    def __init__(self, code):
        self.code = code
        self.tokens = []
        self.errors = []

    def add_token(self, type_, value):
        self.tokens.append(Token(type_, value))

    def error(self, msg):
        self.errors.append(msg)

    def tokenize(self):

        i = 0
        n = len(self.code)

        while i < n:

            c = self.code[i]

            # пробелы
            if c.isspace():
                i += 1
                continue

            # строки
            if c == '"':

                j = i + 1
                value = ""

                while j < n and self.code[j] != '"':
                    value += self.code[j]
                    j += 1

                if j >= n:
                    self.error("Ошибка: незакрытая строковая константа")
                    break

                self.add_token("STRING", value)
                i = j + 1
                continue

            # числа
            if c.isdigit():

                num = c
                j = i + 1
                dot_count = 0

                while j < n and (
                    self.code[j].isdigit() or self.code[j] == "."
                ):

                    if self.code[j] == ".":
                        dot_count += 1

                        if dot_count > 1:
                            self.error(
                                f"Ошибка: некорректное число {num + self.code[j]}"
                            )

                    num += self.code[j]
                    j += 1

                if j < n and self.code[j].isalpha():

                    ident = num + self.code[j]

                    self.error(
                        f"Ошибка: недопустимый идентификатор '{ident}'"
                    )

                    while j < n and self.code[j].isalnum():
                        j += 1

                    i = j
                    continue

                if "." in num:
                    self.add_token("FLOAT", num)
                else:
                    self.add_token("INT", num)

                i = j
                continue

            # идентификаторы
            if c.isalpha() or c == "_":

                ident = c
                j = i + 1

                while j < n and (
                    self.code[j].isalnum() or self.code[j] == "_"
                ):
                    ident += self.code[j]
                    j += 1

                if ident in KEYWORDS:
                    self.add_token("KEYWORD", ident)

                elif ident in BOOLEAN:
                    self.add_token("BOOLEAN", ident)

                else:
                    self.add_token("IDENTIFIER", ident)

                i = j
                continue

            # операторы
            if i + 1 < n and self.code[i:i + 2] in OPERATORS:
                self.add_token("OPERATOR", self.code[i:i + 2])
                i += 2
                continue

            if c in OPERATORS:
                self.add_token("OPERATOR", c)
                i += 1
                continue

            # разделители
            if c in SEPARATORS:
                self.add_token("SEPARATOR", c)
                i += 1
                continue

            self.error(f"Ошибка: недопустимый символ '{c}'")
            i += 1

        return self.tokens

    def get_token_stream(self):
        return [(t.type, t.value) for t in self.tokens]


# лр3
class ASTNode:

    def __init__(self, type_, value=None, children=None):
        self.type = type_
        self.value = value
        self.children = children if children is not None else []

    def __repr__(self, level=0):

        indent = "  " * level

        result = f"{indent}{self.type}"

        if self.value is not None:
            result += f": {self.value}"

        result += "\n"

        if self.children:
            for child in self.children:

                if isinstance(child, ASTNode):
                    result += child.__repr__(level + 1)

                else:
                    result += "  " * (level + 1) + str(child) + "\n"

        return result


class Parser:

    def __init__(self, tokens):

        self.tokens = tokens
        self.pos = 0
        self.errors = []

    def current(self):

        if self.pos < len(self.tokens):
            return self.tokens[self.pos]

        return ("EOF", "")

    def advance(self):
        self.pos += 1

    def error(self, expected):

        token = self.current()

        self.errors.append(
            f"Ошибка: ожидалось {expected}, найдено {token} "
            f"на позиции {self.pos}"
        )

    def match(self, type_, value=None):

        token = self.current()

        if token[0] == type_ and (
            value is None or token[1] == value
        ):

            self.advance()
            return token

        else:
            self.error(f"{type_} {value if value else ''}")
            return None

    # PROGRAM
    def parse_program(self):

        children = []

        children.append(self.parse_include())
        children.append(self.parse_using())
        children.append(self.parse_main())

        return ASTNode("Program", children=children)

    # INCLUDE
    def parse_include(self):

        self.match("SEPARATOR", "#")
        self.match("KEYWORD", "include")
        self.match("SEPARATOR", "<")

        lib = self.match("IDENTIFIER")

        self.match("SEPARATOR", ">")

        return ASTNode(
            "Include",
            value=lib[1] if lib else None
        )

    # USING
    def parse_using(self):

        self.match("KEYWORD", "using")
        self.match("KEYWORD", "namespace")

        ns = self.match("IDENTIFIER")

        self.match("SEPARATOR", ";")

        return ASTNode(
            "Using",
            value=ns[1] if ns else None
        )

    # MAIN
    def parse_main(self):

        self.match("KEYWORD", "int")
        self.match("IDENTIFIER", "main")

        self.match("SEPARATOR", "(")
        self.match("SEPARATOR", ")")

        body = self.parse_block()

        return ASTNode(
            "MainFunction",
            children=[body]
        )

    # BLOCK
    def parse_block(self):

        self.match("SEPARATOR", "{")

        statements = []

        while (
            self.current()[1] != "}"
            and self.current()[0] != "EOF"
        ):

            stmt = self.parse_statement()

            if stmt:
                statements.append(stmt)

        self.match("SEPARATOR", "}")

        return ASTNode(
            "Body",
            children=statements
        )

    # STATEMENT
    def parse_statement(self):

        token = self.current()

        if token == ("KEYWORD", "int"):
            return self.parse_vardecl()

        elif token == ("IDENTIFIER", "cout"):
            return self.parse_cout()

        elif token == ("KEYWORD", "return"):
            return self.parse_return()

        else:
            self.error("оператор")
            self.advance()
            return None

    # VAR DECL
    def parse_vardecl(self):

        self.match("KEYWORD", "int")

        name = self.match("IDENTIFIER")

        value = None

        if self.current() == ("OPERATOR", "="):

            self.match("OPERATOR", "=")

            value = self.parse_expression()

        self.match("SEPARATOR", ";")

        return ASTNode(
            "VarDecl",
            children=[
                ASTNode(
                    "type",
                    value="int"
                ),
                ASTNode(
                    "name",
                    value=name[1] if name else None
                ),
                ASTNode(
                    "value",
                    value=value
                )
            ]
        )

    # COUT
    def parse_cout(self):

        self.match("IDENTIFIER", "cout")

        args = []

        while True:

            if self.current() == ("OPERATOR", "<<"):

                self.match("OPERATOR", "<<")

                expr = self.parse_expression()

                args.append(expr)

            else:
                break

            if self.current() == ("OPERATOR", "="):

                self.error("<< (недопустимый '=' в cout)")
                self.advance()

        self.match("SEPARATOR", ";")

        return ASTNode(
            "CoutStmt",
            children=args
        )

    # RETURN
    def parse_return(self):

        self.match("KEYWORD", "return")

        value = self.parse_expression()

        self.match("SEPARATOR", ";")

        return ASTNode(
            "ReturnStmt",
            children=[
                ASTNode(
                    "value",
                    value=value
                )
            ]
        )

    # EXPRESSION
    def parse_expression(self):

        token = self.current()

        if token[0] in [
            "IDENTIFIER",
            "INT",
            "STRING"
        ]:

            self.advance()
            return token[1]

        else:
            self.error("выражение")
            self.advance()
            return None


# лр4
class SemanticAnalyzer:

    def __init__(self):

        self.symbol_table = {}
        self.errors = []
        self.triads = []
        self.triad_counter = 1

    def error(self, msg):
        self.errors.append(msg)

    def add_triad(self, op, a1, a2="-"):

        self.triads.append(
            (self.triad_counter, op, a1, a2)
        )

        self.triad_counter += 1

    def analyze(self, node):

        if node is None:
            return

        method = getattr(
            self,
            f"analyze_{node.type}",
            self.generic
        )

        method(node)

    def generic(self, node):

        if not hasattr(node, "children"):
            return

        for child in node.children:

            if hasattr(child, "type"):
                self.analyze(child)

    def analyze_Program(self, node):
        self.generic(node)

    def analyze_MainFunction(self, node):

        self.symbol_table["main"] = {
            "type": "int",
            "declared": True,
            "initialized": True,
            "scope": "global"
        }

        self.generic(node)

    def analyze_VarDecl(self, node):

        name = None
        value = None
        declared_type = "int"

        for ch in node.children:

            if ch.type == "name":
                name = ch.value

            elif ch.type == "value":
                value = ch.value

            elif ch.type == "type":
                declared_type = ch.value

        if name in self.symbol_table:

            self.error(
                f"Повторное объявление переменной '{name}'"
            )
            return

        initialized = value is not None

        # определение типа значения
        value_type = None

        if value is not None:

            if isinstance(value, str):

                if value.isdigit():
                    value_type = "int"

                else:
                    value_type = "string"

        # проверка типов
        if value is not None:

            if declared_type == "int" and value_type != "int":

                self.error(
                    f"Несоответствие типов: "
                    f"переменная '{name}' "
                    f"имеет тип int, "
                    f"но получает {value_type}"
                )

        self.symbol_table[name] = {
            "type": declared_type,
            "declared": True,
            "initialized": initialized,
            "scope": "main"
        }

        if value is not None:
            self.add_triad(":=", name, value)

    def analyze_CoutStmt(self, node):

        for child in node.children:

            value = child

            if isinstance(value, str):

                if (
                    value.isidentifier()
                    and value != "endl"
                    and value != "cout"
                ):

                    if value not in self.symbol_table:

                        self.error(
                            f"Использование необъявленной "
                            f"переменной '{value}'"
                        )

            self.add_triad("cout", value, "-")

    def analyze_ReturnStmt(self, node):

        value = None

        for ch in node.children:

            if ch.type == "value":
                value = ch.value

        if not str(value).isdigit():

            self.error(
                "Функция main должна возвращать int"
            )

        self.add_triad("return", value, "-")


# вывод результатов
def print_symbol_table(symbol_table):

    print("\n--- ТАБЛИЦА СИМВОЛОВ ---")

    print(
        f"{'Имя':10}"
        f"{'Тип':10}"
        f"{'Объявлена':15}"
        f"{'Инициализирована':20}"
        f"{'Область'}"
    )

    for name, info in symbol_table.items():

        print(
            f"{name:10}"
            f"{info['type']:10}"
            f"{str(info['declared']):15}"
            f"{str(info['initialized']):20}"
            f"{info['scope']}"
        )


def print_triads(triads):

    print("\n--- ТРИАДЫ ---")

    for t in triads:
        print(f"{t[0]}) ({t[1]}, {t[2]}, {t[3]})")


if __name__ == "__main__":

    print("\n==============================")
    print("КОМПИЛЯТОР: ЛР1 - ЛР4")
    print("==============================")

    INPUT_FILE = "test.cpp"


    print("\n[1] ПРЕПРОЦЕССИНГ")

    if not os.path.exists(INPUT_FILE):

        print(f"Ошибка: файл {INPUT_FILE} не найден")
        exit()

    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        source_code = f.read()

    cleaned_code = clean_code(source_code)

    # КРИТИЧЕСКАЯ ОШИБКА
    if cleaned_code is None:

        print("\nКомпиляция остановлена.")
        exit()

    print("\nОчищенный код:\n")
    print(cleaned_code)


    print("\n[2] ЛЕКСИЧЕСКИЙ АНАЛИЗ")

    lexer = Lexer(cleaned_code)

    lexer.tokenize()

    print("\n--- ТОКЕНЫ ---")

    for token in lexer.tokens:
        print(f"{token.type:12} -> {token.value}")

    # КРИТИЧЕСКИЕ ЛЕКСИЧЕСКИЕ ОШИБКИ
    if lexer.errors:

        print("\n--- ЛЕКСИЧЕСКИЕ ОШИБКИ ---")

        for err in lexer.errors:
            print(err)

        print("\nКомпиляция остановлена.")
        exit()

    tokens = lexer.get_token_stream()


    print("\n[3] СИНТАКСИЧЕСКИЙ АНАЛИЗ")

    parser = Parser(tokens)

    ast = parser.parse_program()

    print("\n--- AST ---")
    print(ast)

    # КРИТИЧЕСКИЕ СИНТАКСИЧЕСКИЕ ОШИБКИ
    if parser.errors:

        print("\n--- СИНТАКСИЧЕСКИЕ ОШИБКИ ---")

        for err in parser.errors:
            print(err)

        print("\nКомпиляция остановлена.")
        exit()


    print("\n[4] СЕМАНТИЧЕСКИЙ АНАЛИЗ")

    semantic = SemanticAnalyzer()

    semantic.analyze(ast)

    print_symbol_table(semantic.symbol_table)

    print_triads(semantic.triads)

    if semantic.errors:

        print("\n--- СЕМАНТИЧЕСКИЕ ОШИБКИ ---")

        for err in semantic.errors:
            print(err)

        print("\nКомпиляция завершена с семантическими ошибками.")

    else:

        print("\nСемантический анализ завершён успешно.")
        print("\nКОМПИЛЯЦИЯ УСПЕШНО ЗАВЕРШЕНА.")