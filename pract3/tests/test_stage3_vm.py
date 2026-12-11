"""Тесты для Этапа 3: интерпретатор, память, CSV-дамп и копирование массива."""

import csv
from pathlib import Path
import tempfile
import unittest

from src.assembler import assemble_to_ir
from src.encoder import encode_program
from src.vm import VirtualMachine
from src.vm_cli import main as vm_cli_main


COPY_ARRAY_ASM = """
# Инициализация исходного массива по адресам 0..2: [10, 20, 30]
LOAD 0
LOAD 10
WRITE

LOAD 1
LOAD 20
WRITE

LOAD 2
LOAD 30
WRITE

# Копирование элементов 0..2 в адреса 10..12
LOAD 10
LOAD 0
READ
WRITE

LOAD 11
LOAD 1
READ
WRITE

LOAD 12
LOAD 2
READ
WRITE
"""


class TestStageThreeVM(unittest.TestCase):
    """Проверки выполнения базовых команд и выгрузки дампа памяти."""

    def test_copy_array_and_csv_dump(self) -> None:
        """Копирует массив в памяти и проверяет CSV-дамп диапазона."""
        program = encode_program(assemble_to_ir(COPY_ARRAY_ASM))
        with tempfile.TemporaryDirectory() as tmp_dir:
            bin_path = Path(tmp_dir) / "copy.bin"
            csv_path = Path(tmp_dir) / "dump.csv"
            bin_path.write_bytes(program)

            code = vm_cli_main([str(bin_path), str(csv_path), "0:12"])
            self.assertEqual(code, 0)
            self.assertTrue(csv_path.exists())

            with csv_path.open("r", encoding="utf-8", newline="") as file:
                rows = list(csv.reader(file))

        self.assertEqual(rows[0], ["address", "value"])
        values_by_addr = {int(addr): int(val) for addr, val in rows[1:]}
        self.assertEqual(values_by_addr[0], 10)
        self.assertEqual(values_by_addr[1], 20)
        self.assertEqual(values_by_addr[2], 30)
        self.assertEqual(values_by_addr[10], 10)
        self.assertEqual(values_by_addr[11], 20)
        self.assertEqual(values_by_addr[12], 30)

    def test_separate_code_and_data_memory(self) -> None:
        """Проверяет, что память команд и память данных не пересекаются."""
        program = encode_program(assemble_to_ir("LOAD 0\nLOAD 769\nWRITE"))
        vm = VirtualMachine(memory_size=64)
        vm.load_program(program)
        vm.run()
        self.assertEqual(vm.data_memory[0], 769)
        self.assertGreater(len(vm.code_memory), 0)


if __name__ == "__main__":
    unittest.main()