"""Декодирование машинного кода УВМ в промежуточное представление."""

from src.isa import COMMANDS, CommandSpec, Instruction, OPERAND_START_BIT

OPCODE_MASK = (1 << OPERAND_START_BIT) - 1


def _spec_by_opcode(opcode: int) -> CommandSpec:
    """Находит описание команды по числовому коду операции A."""
    for spec in COMMANDS.values():
        if spec.opcode == opcode:
            return spec
    raise ValueError(f"Неизвестный код операции A={opcode}")


def decode_at(code: bytes | bytearray, offset: int) -> Instruction:
    """Декодирует одну инструкцию начиная со смещения offset в code."""
    if offset < 0 or offset >= len(code):
        raise ValueError(f"Некорректное смещение команды: {offset}")

    first_byte = code[offset]
    opcode = first_byte & OPCODE_MASK
    spec = _spec_by_opcode(opcode)

    end = offset + spec.size
    if end > len(code):
        raise ValueError(
            f"Недостаточно байтов для команды {spec.mnemonic} "
            f"на позиции {offset} (нужно {spec.size})"
        )

    chunk = code[offset:end]
    word = int.from_bytes(chunk, byteorder="little")
    operand = (word >> OPERAND_START_BIT) if spec.has_operand else None

    return Instruction(
        mnemonic=spec.mnemonic,
        opcode=spec.opcode,
        operand=operand,
        size=spec.size,
    )