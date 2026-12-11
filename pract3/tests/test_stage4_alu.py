"""Тесты для Этапа 4: выполнение операции сложения в АЛУ УВМ."""

import csv
from pathlib import Path
import tempfile
import unittest

from src.assembler import assemble_to_ir
from src.encoder import encode_program
from src.vm_cli import main as vm_cli_main


ADD_TEST_ASM = """
# Записываем в ячейку памяти [5] значение 12
LOAD 5
LOAD 12
WRITE

# Берём адрес 5 со стека, прибавляем значение из ячейки [5 + 0] (12) -> 17
LOAD 5
ADD 0

# Сохраняем результат 17 в ячейку памяти [6]
LOAD 6
LOAD 17
WRITE
"""


class TestStageFourALU(unittest.TestCase):
    """Проверки работы команды сложения ADD и записи результата в память."""

    def test_add_with_offset_and_memory_dump(self) -> None:
        """Проверяет сложение и сохранение результата в памяти через CSV."""
        program = encode_program(assemble_to_ir(ADD_TEST_ASM))
        with tempfile.TemporaryDirectory() as tmp_dir:
            bin_path = Path(tmp_dir) / "add_test.bin"
            csv_path = Path(tmp_dir) / "add_dump.csv"
            bin_path.write_bytes(program)

            code = vm_cli_main([str(bin_path), str(csv_path), "5:6"])
            self.assertEqual(code, 0)

            with csv_path.open("r", encoding="utf-8", newline="") as file:
                rows = list(csv.reader(file))

        values = {int(addr): int(val) for addr, val in rows[1:]}
        self.assertEqual(values[5], 12)
        self.assertEqual(values[6], 17)


if __name__ == "__main__":
    unittest.main()