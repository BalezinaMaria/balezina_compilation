import re
from dataclasses import dataclass

KEYWORDS = {"include", "using", "namespace", "int", "return", "void"}
OPERATORS = {"=", "<<", ">>"}
SEPARATORS = {"<", ">", ";", ",", "(", ")", "{", "}", "#"}
BOOLEAN = {"true", "false"}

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

                while j < n and (self.code[j].isdigit() or self.code[j] == "."):
                    if self.code[j] == ".":
                        dot_count += 1
                        if dot_count > 1:
                            self.error(f"Ошибка: некорректное число {num + self.code[j]}")
                    
                    num += self.code[j]
                    j += 1

                if j < n and self.code[j].isalpha():
                    ident = num + self.code[j]
                    self.error(f"Ошибка: недопустимый идентификатор '{ident}'")

                    while j < n and self.code[j].isalnum():
                        j += 1

                    i = j
                    continue

                if any(ch.isalpha() for ch in num):
                    self.error(f"Ошибка: некорректное число {num}")
                    i = j
                    continue

                if "." in num:
                    self.add_token("FLOAT", num)
                else:
                    self.add_token("INT", num)

                i = j
                continue

            if c.isalpha() or c == "_":
                ident = c
                j = i + 1

                while j < n and (self.code[j].isalnum() or self.code[j] == "_"):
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

            if i + 1 < n and self.code[i:i+2] in OPERATORS:
                self.add_token("OPERATOR", self.code[i:i+2])
                i += 2
                continue

            if c in OPERATORS:
                self.add_token("OPERATOR", c)
                i += 1
                continue

            if c in SEPARATORS:
                self.add_token("SEPARATOR", c)
                i += 1
                continue

            self.error(f"Ошибка: недопустимый символ '{c}'")
            i += 1

        return self.tokens

    # поток для синтаксического анализатора
    def get_token_stream(self):
        return [(t.type, t.value) for t in self.tokens]

if __name__ == "__main__":
    with open("cleaned_test.cpp", "r", encoding="utf-8") as f:
        code = f.read()

    lexer = Lexer(code)
    lexer.tokenize()

    print("\n--- ТАБЛИЦА ЛЕКСЕМ ---")
    for t in lexer.tokens:
        print(f"{t.type:12} -> {t.value}")

    print("\n--- ПОСЛЕДОВАТЕЛЬНОСТЬ ДЛЯ СИНТАКСИЧЕСКОГО АНАЛИЗА ---")
    print(lexer.get_token_stream())

    if lexer.errors:
        print("\n--- ОШИБКИ ---")
        for e in lexer.errors:
            print(e)

    print("\n--- ИТОГ АНАЛИЗА ---")
    print(f"Лексический анализ завершён {'успешно' if not lexer.errors else 'с ошибками'}.")
    print(f"Обнаружено {len(lexer.tokens)} токенов.")
    print(f"Ошибок найдено: {len(lexer.errors)}.")
