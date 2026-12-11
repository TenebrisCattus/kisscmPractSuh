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
        ir_lines = [line for line in lines if line.startswith("[")]
        self.assertEqual(
            ir_lines,
            [
                "[0] A=18, B=769",
                "[1] A=14",
                "[2] A=53",
                "[3] A=21, B=255",
            ],
        )