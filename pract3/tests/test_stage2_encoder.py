"""Тесты для Этапа 2: кодирование инструкций УВМ в машинный код."""

from contextlib import redirect_stdout
import io
from pathlib import Path
import tempfile
import unittest

from src.assembler import assemble_to_ir
from src.cli import main as cli_main
from src.encoder import encode_instruction, encode_program, format_bytes_hex


class TestStageTwoEncoder(unittest.TestCase):
    """Проверки формирования байтов и вывода в тестовом режиме."""

    def test_spec_byte_sequences(self) -> None:
        """Сверяет байтовые последовательности со спецификацией УВМ."""
        load_instr = assemble_to_ir("LOAD 769")[0]
        read_instr = assemble_to_ir("READ")[0]
        write_instr = assemble_to_ir("WRITE")[0]
        add_instr = assemble_to_ir("ADD 255")[0]

        self.assertEqual(
            encode_instruction(load_instr),
            bytes([0x52, 0xC0, 0x00, 0x00, 0x00]),
        )
        self.assertEqual(encode_instruction(read_instr), bytes([0x0E]))
        self.assertEqual(encode_instruction(write_instr), bytes([0x35]))
        self.assertEqual(
            encode_instruction(add_instr),
            bytes([0xD5, 0x3F, 0x00]),
        )

    def test_cli_writes_binary_and_prints_summary(self) -> None:
        """Проверяет запись бинарного файла и вывод при запуске CLI."""
        asm_path = Path(__file__).with_name("spec_sample.asm")
        source = asm_path.read_text(encoding="utf-8")
        expected_bytes = encode_program(assemble_to_ir(source))

        buffer = io.StringIO()
        with tempfile.TemporaryDirectory() as tmp_dir:
            out_path = Path(tmp_dir) / "program.bin"
            with redirect_stdout(buffer):
                code = cli_main([str(asm_path), str(out_path), "--test"])
            actual_bytes = out_path.read_bytes()

        self.assertEqual(code, 0)
        self.assertEqual(actual_bytes, expected_bytes)
        output = buffer.getvalue()
        self.assertIn("Ассемблировано команд: 4", output)
        self.assertIn(
            f"Байты: {format_bytes_hex(expected_bytes)}",
            output,
        )


if __name__ == "__main__":
    unittest.main()