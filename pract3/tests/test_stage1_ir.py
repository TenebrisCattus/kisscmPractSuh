"""Тесты для Этапа 1: разбор ассемблера и промежуточное представление."""

from contextlib import redirect_stdout
import io
from pathlib import Path
import tempfile
import unittest

from src.assembler import AssemblerError, assemble_to_ir
from src.cli import main as cli_main
from src.isa import Instruction


EXPECTED_SPEC_IR = [
    Instruction(mnemonic="LOAD", opcode=18, operand=769, size=5),
    Instruction(mnemonic="READ", opcode=14, operand=None, size=1),
    Instruction(mnemonic="WRITE", opcode=53, operand=None, size=1),
    Instruction(mnemonic="ADD", opcode=21, operand=255, size=3),
]


class TestStageOneAssemblerIR(unittest.TestCase):
    """Проверки трансляции в IR и вывода в тестовом режиме."""

    def test_spec_program_ir(self) -> None:
        """Сверяет IR тестовой программы со спецификацией УВМ."""
        asm_path = Path(__file__).with_name("spec_sample.asm")
        source = asm_path.read_text(encoding="utf-8")
        result = assemble_to_ir(source)
        self.assertEqual(result, EXPECTED_SPEC_IR)

    def test_comments_and_blank_lines(self) -> None:
        """Проверяет игнорирование пустых строк и комментариев '#'."""
        source = "\n  # комментарий\nload 769 # inline\n   \nread\n"
        result = assemble_to_ir(source)
        self.assertEqual(
            result,
            [
                Instruction(mnemonic="LOAD", opcode=18, operand=769, size=5),
                Instruction(mnemonic="READ", opcode=14, operand=None, size=1),
            ],
        )

    def test_invalid_operand_raises(self) -> None:
        """Проверяет ошибку при выходе операнда за допустимые границы."""
        max_add = (1 << 14) - 1
        with self.assertRaises(AssemblerError):
            assemble_to_ir(f"ADD {max_add + 1}")

    def test_cli_test_mode_output(self) -> None:
        """Проверяет вывод полей и значений в режиме тестирования CLI."""
        asm_path = Path(__file__).with_name("spec_sample.asm")
        buffer = io.StringIO()
        with tempfile.TemporaryDirectory() as tmp_dir:
            out_path = Path(tmp_dir) / "out.bin"
            with redirect_stdout(buffer):
                code = cli_main([str(asm_path), str(out_path), "--test"])

        self.assertEqual(code, 0)
        lines = buffer.getvalue().strip().splitlines()
        self.assertEqual(
            lines,
            [
                "[0] A=18, B=769",
                "[1] A=14",
                "[2] A=53",
                "[3] A=21, B=255",
            ],
        )


if __name__ == "__main__":
    unittest.main()