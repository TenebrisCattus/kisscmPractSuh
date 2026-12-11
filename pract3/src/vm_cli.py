"""CLI интерпретатора учебной виртуальной машины (УВМ)."""

import argparse
from pathlib import Path
import sys

from src.vm import VMError, VirtualMachine


def parse_address_range(raw_range: str) -> tuple[int, int]:
    """Разбирает строку вида 'start:end' в пару границ адресов."""
    parts = raw_range.split(":")
    expected_parts = 2
    if len(parts) != expected_parts:
        raise ValueError(
            f"Неверный формат диапазона '{raw_range}', ожидается 'start:end'"
        )
    try:
        start = int(parts[0], 0)
        end = int(parts[1], 0)
    except ValueError as exc:
        raise ValueError(
            f"Границы диапазона должны быть целыми числами: '{raw_range}'"
        ) from exc
    if start < 0 or end < start:
        raise ValueError(
            f"Некорректные границы диапазона: {start}..{end}"
        )
    return start, end


def build_parser() -> argparse.ArgumentParser:
    """Создаёт парсер аргументов командной строки интерпретатора."""
    parser = argparse.ArgumentParser(
        description="Интерпретатор учебной виртуальной машины (УВМ)."
    )
    parser.add_argument(
        "program_file",
        type=Path,
        help="Путь к бинарному файлу с ассемблированной программой",
    )
    parser.add_argument(
        "dump_file",
        type=Path,
        help="Путь к CSV-файлу для сохранения дампа памяти",
    )
    parser.add_argument(
        "memory_range",
        help="Диапазон адресов памяти данных в формате start:end",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    """Точка входа CLI-приложения интерпретатора."""
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        start_addr, end_addr = parse_address_range(args.memory_range)
        program_bytes = args.program_file.read_bytes()
        vm = VirtualMachine()
        vm.load_program(program_bytes)
        vm.run()
        vm.dump_memory_csv(args.dump_file, start_addr, end_addr)
    except (OSError, ValueError, VMError) as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        return 1

    print(f"Дамп памяти сохранён в: {args.dump_file}")
    return 0


if __name__ == "__main__":
    sys.exit(main())