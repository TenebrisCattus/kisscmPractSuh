"""Спецификация команд учебной виртуальной машины (УВМ)."""

from dataclasses import dataclass


@dataclass(frozen=True)
class CommandSpec:
    """Описание одной команды спецификации УВМ."""

    mnemonic: str
    opcode: int
    size: int
    operand_bits: int = 0

    @property
    def has_operand(self) -> bool:
        """Возвращает True, если команда принимает операнд B."""
        return self.operand_bits > 0

    @property
    def max_operand(self) -> int | None:
        """Возвращает максимальное значение поля B или None."""
        if not self.has_operand:
            return None
        return (1 << self.operand_bits) - 1


@dataclass(frozen=True)
class Instruction:
    """Элемент промежуточного представления ассемблированной команды."""

    mnemonic: str
    opcode: int
    operand: int | None
    size: int


OPCODE_BITS = 6
OPERAND_START_BIT = 6

COMMANDS: dict[str, CommandSpec] = {
    "LOAD": CommandSpec(
        mnemonic="LOAD",
        opcode=18,
        size=5,
        operand_bits=30,
    ),
    "READ": CommandSpec(
        mnemonic="READ",
        opcode=14,
        size=1,
        operand_bits=0,
    ),
    "WRITE": CommandSpec(
        mnemonic="WRITE",
        opcode=53,
        size=1,
        operand_bits=0,
    ),
    "ADD": CommandSpec(
        mnemonic="ADD",
        opcode=21,
        size=3,
        operand_bits=14,
    ),
}