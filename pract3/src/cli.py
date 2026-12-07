"""Интерфейс командной строки (CLI) ассемблера УВМ."""

import argparse
from pathlib import Path
import sys

from src.assembler import AssemblerError, assemble_to_ir
from src.isa import Instruction


def build_parser() -> argparse.ArgumentParser:
    """Создаёт парсер аргументов командной строки ассемблера."""
    parser = argparse.ArgumentParser(
        description="Ассемблер учебной виртуальной машины (УВМ)."
    )
    parser.add_argument(
        "input_file",
        type=Path,
        help="Путь к исходному файлу с текстом программы",
    )
    parser.add_argument(
        "output_file",
        type=Path,
        help="Путь к двоичному файлу-результату",
    )
    parser.add_argument(
        "-t",
        "--test",
        action="store_true",
        help="Включить режим тестирования",
    )
    return parser


def format_instruction_ir(instruction: Instruction) -> str:
    """Форматирует инструкцию IR в виде полей и значений."""
    if instruction.operand is None:
        return f"A={instruction.opcode}"
    return f"A={instruction.opcode}, B={instruction.operand}"


def print_ir_test_output(instructions: list[Instruction]) -> None:
    """Выводит промежуточное представление программы в тестовом режиме."""
    for index, instruction in enumerate(instructions):
        formatted = format_instruction_ir(instruction)
        print(f"[{index}] {formatted}")


def main(argv: list[str] | None = None) -> int:
    """Точка входа CLI-приложения ассемблера."""
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        source_text = args.input_file.read_text(encoding="utf-8")
        instructions = assemble_to_ir(source_text)
    except (OSError, AssemblerError) as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        return 1

    if args.test:
        print_ir_test_output(instructions)

    return 0


if __name__ == "__main__":
    sys.exit(main())