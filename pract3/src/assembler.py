"""Транслятор текста ассемблера в промежуточное представление УВМ."""

from src.isa import COMMANDS, CommandSpec, Instruction


class AssemblerError(ValueError):
    """Ошибка синтаксиса или семантики при разборе программы."""


def strip_comment(line: str) -> str:
    """Удаляет комментарий начиная с '#' и лишние пробелы по краям."""
    code_part = line.split("#", maxsplit=1)[0]
    return code_part.strip()


def parse_operand(
    token: str | None,
    spec: CommandSpec,
    line_number: int,
) -> int | None:
    """Проверяет и преобразует операнд B в соответствии со спецификацией."""
    if not spec.has_operand:
        if token is not None:
            raise AssemblerError(
                f"Строка {line_number}: команда {spec.mnemonic} "
                "не принимает аргументы"
            )
        return None

    if token is None:
        raise AssemblerError(
            f"Строка {line_number}: команда {spec.mnemonic} требует аргумент"
        )

    try:
        value = int(token, 0)
    except ValueError as exc:
        raise AssemblerError(
            f"Строка {line_number}: некорректный числовой аргумент '{token}'"
        ) from exc

    max_value = spec.max_operand
    if value < 0 or (max_value is not None and value > max_value):
        raise AssemblerError(
            f"Строка {line_number}: аргумент {value} вне допустимого "
            f"диапазона для {spec.mnemonic} (0..{max_value})"
        )

    return value


def parse_line(line: str, line_number: int) -> Instruction | None:
    """Разбирает одну строку исходного текста в объект Instruction."""
    cleaned = strip_comment(line)
    if not cleaned:
        return None

    parts = cleaned.split()
    max_parts = 2
    if len(parts) > max_parts:
        raise AssemblerError(
            f"Строка {line_number}: слишком много элементов в команде"
        )

    mnemonic = parts[0].upper()
    spec = COMMANDS.get(mnemonic)
    if spec is None:
        raise AssemblerError(
            f"Строка {line_number}: неизвестная команда '{parts[0]}'"
        )

    raw_operand = parts[1] if len(parts) == max_parts else None
    operand = parse_operand(raw_operand, spec, line_number)

    return Instruction(
        mnemonic=spec.mnemonic,
        opcode=spec.opcode,
        operand=operand,
        size=spec.size,
    )


def assemble_to_ir(source_text: str) -> list[Instruction]:
    """Переводит весь текст программы в список инструкций IR."""
    instructions: list[Instruction] = []
    for line_number, line in enumerate(source_text.splitlines(), start=1):
        instruction = parse_line(line, line_number)
        if instruction is not None:
            instructions.append(instruction)
    return instructions