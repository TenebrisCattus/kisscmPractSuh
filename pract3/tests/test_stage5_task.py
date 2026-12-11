"""Тесты для Этапа 5: сложение вектора длины 7 с числом 19 и CSV-дамп."""

import csv
from pathlib import Path
import tempfile
import unittest

from src.assembler import assemble_to_ir
from src.encoder import encode_program
from src.vm_cli import main as vm_cli_main

VECTOR_LEN = 7
ADD_CONST = 19
SRC_BASE = 0
DST_BASE = 10
TMP_COPY_BASE = 20
TMP_SUM_ADDR = 50


def build_vector_add19_asm(values: list[int]) -> str:
    """Генерирует ассемблерную программу сложения вектора длины 7 с 19."""
    if len(values) != VECTOR_LEN:
        raise ValueError(f"Ожидается вектор длины {VECTOR_LEN}")

    lines: list[str] = ["# Инициализация исходного вектора (адреса 0..6)"]
    for idx, val in enumerate(values):
        lines.append(f"LOAD {SRC_BASE + idx}")
        lines.append(f"LOAD {val}")
        lines.append("WRITE")

    lines.append("# Поэлементное сложение с 19 и запись в новый вектор (10..16)")
    for idx in range(VECTOR_LEN):
        src_addr = SRC_BASE + idx
        dst_addr = DST_BASE + idx
        tmp_addr = TMP_COPY_BASE + idx
        offset = ADD_CONST + 1 + idx - ADD_CONST

        lines.append(f"LOAD {tmp_addr}")
        lines.append(f"LOAD {src_addr}")
        lines.append("READ")
        lines.append("WRITE")

        lines.append(f"LOAD {TMP_SUM_ADDR}")
        lines.append(f"LOAD {ADD_CONST}")
        lines.append(f"ADD {offset}")
        lines.append("WRITE")

        lines.append(f"LOAD {dst_addr}")
        lines.append(f"LOAD {TMP_SUM_ADDR}")
        lines.append("READ")
        lines.append("WRITE")

    return "\n".join(lines) + "\n"


class TestStageFiveTask(unittest.TestCase):
    """Проверки тестовой задачи и трёх примеров на различных данных."""

    def _run_and_read_result(self, values: list[int]) -> list[int]:
        """Ассемблирует, запускает программу и читает вектор 10..16 из CSV."""
        asm_code = build_vector_add19_asm(values)
        program = encode_program(assemble_to_ir(asm_code))
        with tempfile.TemporaryDirectory() as tmp_dir:
            bin_path = Path(tmp_dir) / "vec_add19.bin"
            csv_path = Path(tmp_dir) / "vec_dump.csv"
            bin_path.write_bytes(program)

            code = vm_cli_main(
                [str(bin_path), str(csv_path), f"{DST_BASE}:{DST_BASE + 6}"]
            )
            self.assertEqual(code, 0)

            with csv_path.open("r", encoding="utf-8", newline="") as file:
                rows = list(csv.reader(file))

        by_addr = {int(addr): int(val) for addr, val in rows[1:]}
        return [by_addr[DST_BASE + idx] for idx in range(VECTOR_LEN)]

    def test_main_task_vector_of_seven(self) -> None:
        """Проверяет основную задачу над вектором длины 7 и числом 19."""
        result = self._run_and_read_result([1, 2, 3, 4, 5, 6, 7])
        self.assertEqual(result, [20, 21, 22, 23, 24, 25, 26])

    def test_example_two_multiples_of_ten(self) -> None:
        """Проверяет второй пример с числами, кратными 10."""
        result = self._run_and_read_result([0, 10, 20, 30, 40, 50, 60])
        self.assertEqual(result, [19, 29, 39, 49, 59, 69, 79])

    def test_example_three_larger_numbers(self) -> None:
        """Проверяет третий пример с более крупными числами."""
        result = self._run_and_read_result(
            [100, 250, 500, 769, 1000, 1200, 1500]
        )
        self.assertEqual(result, [119, 269, 519, 788, 1019, 1219, 1519])


if __name__ == "__main__":
    unittest.main()