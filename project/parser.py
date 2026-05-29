from dataclasses import dataclass
from lexer import Lexer

@dataclass
class ASTNode:
    # type: str
    # value: any = None
    # children: list = None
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
            f"Ошибка: ожидалось {expected}, найдено {token} на позиции {self.pos}"
        )

    def match(self, type_, value=None):
        token = self.current()
        if token[0] == type_ and (value is None or token[1] == value):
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
        return ASTNode("Include", value=lib[1] if lib else None)

    # USING
    def parse_using(self):
        self.match("KEYWORD", "using")
        self.match("KEYWORD", "namespace")
        ns = self.match("IDENTIFIER")
        self.match("SEPARATOR", ";")
        return ASTNode("Using", value=ns[1] if ns else None)

    # MAIN
    def parse_main(self):
        self.match("KEYWORD", "int")
        self.match("IDENTIFIER", "main")
        self.match("SEPARATOR", "(")
        self.match("SEPARATOR", ")")
        body = self.parse_block()
        return ASTNode("MainFunction", children=[body])

    # BLOCK
    def parse_block(self):
        self.match("SEPARATOR", "{")
        statements = []

        while self.current()[1] != "}" and self.current()[0] != "EOF":
            stmt = self.parse_statement()
            if stmt:
                statements.append(stmt)

        self.match("SEPARATOR", "}")
        return ASTNode("Body", children=statements)

    # STATEMENTS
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
        self.match("OPERATOR", "=")
        value = self.parse_expression()
        self.match("SEPARATOR", ";")

        return ASTNode("VarDecl", children=[
            ASTNode("name", value=name[1] if name else None),
            ASTNode("value", value=value)
        ])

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

            # ОШИБКА: если встретили "=" внутри cout
            if self.current() == ("OPERATOR", "="):
                self.error("<< (недопустимый '=' в cout)")
                self.advance()

        self.match("SEPARATOR", ";")

        return ASTNode("CoutStmt", children=args)

    # RETURN
    def parse_return(self):
        self.match("KEYWORD", "return")
        value = self.parse_expression()
        self.match("SEPARATOR", ";")

        return ASTNode("ReturnStmt", children=[
            ASTNode("value", value=value)
        ])

    # EXPRESSION
    def parse_expression(self):
        token = self.current()

        if token[0] in ["IDENTIFIER", "INT", "STRING"]:
            self.advance()
            return token[1]
        else:
            self.error("выражение")
            self.advance()
            return None


if __name__ == "__main__":
    with open("cleaned_test.cpp", "r", encoding="utf-8") as f:
        code = f.read()

    lexer = Lexer(code)
    lexer.tokenize()
    tokens = lexer.get_token_stream()

    parser = Parser(tokens)
    ast = parser.parse_program()

    print("\n--- AST ---")
    print(ast)

    print("\n--- ОШИБКИ ---")
    for e in parser.errors:
        print(e)

    print("\n--- ИТОГ ---")
    if parser.errors:
        print("Синтаксический анализ завершён с ошибками.")
    else:
        print("Синтаксический анализ завершён успешно.")