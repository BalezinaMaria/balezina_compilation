from lexer import Lexer
from parser import Parser


class SemanticAnalyzer:
    def __init__(self):
        self.symbol_table = {}
        self.errors = []
        self.triads = []
        self.triad_counter = 1

    # ошибка
    def error(self, msg):
        self.errors.append(msg)

    # триады
    def add_triad(self, op, a1, a2="-"):
        self.triads.append((self.triad_counter, op, a1, a2))
        self.triad_counter += 1

    # запуск обхода
    def analyze(self, node):
        if node is None:
            return

        method = getattr(self, f"analyze_{node.type}", self.generic)
        method(node)

    def generic(self, node):
        if not hasattr(node, "children") or node.children is None:
            return

        for ch in node.children:
            if hasattr(ch, "type"):
                self.analyze(ch)

    def analyze_Program(self, node):
        self.generic(node)

    def analyze_MainFunction(self, node):

        if "main" in self.symbol_table:
            self.error("Повторное объявление main")

        self.symbol_table["main"] = {
            "type": "int",
            "category": "function",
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

            if not hasattr(ch, "type"):
                continue

            t = ch.type.lower()

            if t == "name":
                name = ch.value

            elif t == "value":
                value = ch.value

            elif t == "type":
                declared_type = ch.value   # если вдруг у тебя есть type в AST

        if name is None:
            self.error("Не удалось определить имя переменной")
            return

        if name in self.symbol_table:
            self.error(f"Повторное объявление переменной '{name}'")
            return

        if value is None:
            value_type = None
            initialized = False
        else:
            if isinstance(value, str) and value.isdigit():
                value_type = "int"
            elif isinstance(value, str):
                value_type = "string"
            else:
                value_type = "int"
            initialized = True

        if value is not None:

            if declared_type == "int" and value_type != "int":
                self.error(
                    f"Несоответствие типов: переменная '{name}' "
                    f"объявлена как int, но получает {value_type}"
                )

        self.symbol_table[name] = {
            "type": declared_type,
            "category": "variable",
            "declared": True,
            "initialized": initialized,
            "scope": "main"
        }

        if value is not None:
            self.add_triad(":=", name, value)

    def analyze_CoutStmt(self, node):

        if not hasattr(node, "children"):
            return

        for ch in node.children:

            val = ch

            if hasattr(ch, "value"):
                val = ch.value

            # переменная
            if isinstance(val, str):

                if val == "endl":
                    pass

                elif val.isidentifier():

                    if val not in self.symbol_table:
                        self.error(f"Использование необъявленной переменной '{val}'")

                    else:
                        info = self.symbol_table[val]

                        if not info["initialized"]:
                            self.error(f"Переменная '{val}' не инициализирована")

            self.add_triad("cout", val, "-")

    def analyze_ReturnStmt(self, node):

        value = None

        for ch in node.children:
            if hasattr(ch, "value"):
                value = ch.value

        if value is None:
            self.error("return без значения")
            return

        if not str(value).isdigit():
            self.error("main должен возвращать int")

        self.add_triad("return", value, "-")

    def print_symbol_table(self):

        print("\n--- ТАБЛИЦА СИМВОЛОВ ---")
        print(f"{'Имя':10}{'Тип':10}{'Объявлена':12}{'Инициализирована':18}{'Область'}")

        for name, info in self.symbol_table.items():
            print(
                f"{name:10}"
                f"{info['type']:10}"
                f"{str(info['declared']):12}"
                f"{str(info['initialized']):18}"
                f"{info['scope']}"
            )

    def print_triads(self):

        print("\n--- ТРИАДЫ ---")

        for t in self.triads:
            print(f"{t[0]}) ({t[1]}, {t[2]}, {t[3]})")


if __name__ == "__main__":

    with open("cleaned_test.cpp", "r", encoding="utf-8") as f:
        code = f.read()

    lexer = Lexer(code)
    lexer.tokenize()
    tokens = lexer.get_token_stream()

    parser = Parser(tokens)
    ast = parser.parse_program()

    semantic = SemanticAnalyzer()

    semantic.analyze(ast)

    print("\n--- AST ---")
    print(ast)

    semantic.print_symbol_table()
    semantic.print_triads()

    print("\n--- ОШИБКИ ---")
    for e in semantic.errors:
        print(e)

    print("\n--- ИТОГ ---")
    if semantic.errors:
        print("Семантический анализ завершён с ошибками")
    else:
        print("Семантический анализ успешен")