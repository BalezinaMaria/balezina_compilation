import re
import os

def clean_code(code):
    # Проверка на незакрытые многострочные комментарии
    if code.count("/*") != code.count("*/"):
        print("Ошибка: Незакрытый многострочный комментарий!")
        return None

    # Удаляем многострочные комментарии
    code = re.sub(r'/\*.*?\*/', '', code, flags=re.DOTALL)

    # Удаляем однострочные комментарии
    code = re.sub(r'//.*', '', code)

    code = re.sub(r'[ \t]+ ', ' ', code)

    # Убираем пробелы в начале и конце каждой строки
    lines = [line.strip() for line in code.splitlines()]

    # Оставляем только непустые строки
    lines = [line for line in lines if line]

    # Объединяем обратно в строку
    cleaned_code = '\n'.join(lines)

    return cleaned_code


if __name__ == "__main__":
    input_file = "test.cpp"
    output_file = "cleaned_test.cpp"

    if not os.path.exists(input_file):
        print(f"Ошибка: файл {input_file} не найден!")
    else:
        with open(input_file, "r", encoding="utf-8") as f:
            source_code = f.read()

        cleaned = clean_code(source_code)

        if cleaned is not None:
            with open(output_file, "w", encoding="utf-8") as f:
                f.write(cleaned)
            print(f"Очистка выполнена. Результат сохранён в {output_file}")
