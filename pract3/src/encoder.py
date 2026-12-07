"""Преобразование промежуточного представления УВМ в машинный код."""

from src.isa import Instruction, OPERAND_START_BIT


def encode_instruction(instruction: Instruction) -> bytes:
    """Кодирует одну инструкцию IR в последовательность байтов."""
    word = instruction.opcode
    if instruction.operand is not None:
        word |= instruction.operand << OPERAND_START_BIT
    return word.to_bytes(instruction.size, byteorder="little")


def encode_program(instructions: list[Instruction]) -> bytes:
    """Кодирует весь список инструкций в единый байтовый массив."""
    buffer = bytearray()
    for instruction in instructions:
        buffer.extend(encode_instruction(instruction))
    return bytes(buffer)


def format_bytes_hex(data: bytes) -> str:
    """Форматирует байты в виде '0x52, 0xC0, ...' как в спецификации."""
    return ", ".join(f"0x{byte:02X}" for byte in data)