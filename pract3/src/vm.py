"""Виртуальная машина УВМ: память, стек, цикл выполнения и CSV-дамп."""

from src.isa import COMMANDS, Instruction
import csv
from dataclasses import dataclass, field
from pathlib import Path

from src.decoder import decode_at
from src.isa import Instruction

DEFAULT_MEMORY_SIZE = 65536


class VMError(RuntimeError):
    """Ошибка во время выполнения программы в виртуальной машине."""


@dataclass
class VirtualMachine:
    """Состояние учебной виртуальной машины с раздельной памятью."""

    memory_size: int = DEFAULT_MEMORY_SIZE
    code_memory: bytes = b""
    data_memory: list[int] = field(init=False)
    stack: list[int] = field(default_factory=list)
    pc: int = 0

    def __post_init__(self) -> None:
        """Инициализирует память данных нулями."""
        self.data_memory = [0] * self.memory_size

    def load_program(self, program_bytes: bytes) -> None:
        """Загружает машинный код в память команд и сбрасывает счётчик."""
        self.code_memory = program_bytes
        self.stack.clear()
        self.pc = 0

    def _pop_stack(self) -> int:
        """Снимает верхний элемент со стека или выбрасывает ошибку."""
        if not self.stack:
            raise VMError("Стек пуст: невозможно извлечь значение")
        return self.stack.pop()

    def _check_address(self, address: int) -> None:
        """Проверяет, что адрес находится в пределах памяти данных."""
        if address < 0 or address >= len(self.data_memory):
            raise VMError(f"Адрес памяти вне диапазона: {address}")

    def execute_instruction(self, instruction: Instruction) -> None:
        """Выполняет одну декодированную инструкцию."""
        if instruction.mnemonic == "LOAD":
            if instruction.operand is None:
                raise VMError("LOAD требует операнд")
            self.stack.append(instruction.operand)
            return

        if instruction.mnemonic == "READ":
            address = self._pop_stack()
            self._check_address(address)
            self.stack.append(self.data_memory[address])
            return

        if instruction.mnemonic == "WRITE":
            value = self._pop_stack()
            address = self._pop_stack()
            self._check_address(address)
            self.data_memory[address] = value
            return
            
        if instruction.mnemonic == "ADD":
            self._execute_add(instruction.operand)
            return

        raise VMError(
            f"Команда {instruction.mnemonic} не поддерживается на этом этапе"
        )

    def run(self) -> None:
        """Запускает основной цикл интерпретации до конца памяти команд."""
        while self.pc < len(self.code_memory):
            try:
                instruction = decode_at(self.code_memory, self.pc)
            except ValueError as exc:
                raise VMError(str(exc)) from exc
            self.pc += instruction.size
            self.execute_instruction(instruction)

    def dump_memory_csv(
        self,
        csv_path: Path,
        start_addr: int,
        end_addr: int,
    ) -> None:
        """Сохраняет диапазон адресов памяти данных в CSV-файл."""
        if start_addr < 0 or end_addr < start_addr:
            raise VMError(
                f"Некорректный диапазон адресов: {start_addr}..{end_addr}"
            )
        if end_addr >= len(self.data_memory):
            raise VMError(
                f"Конечный адрес {end_addr} выходит за пределы памяти"
            )

        csv_path.parent.mkdir(parents=True, exist_ok=True)
        with csv_path.open("w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(["address", "value"])
            for addr in range(start_addr, end_addr + 1):
                writer.writerow([addr, self.data_memory[addr]])
                
    def _execute_add(self, offset: int | None) -> None:
        """Выполняет команду сложения по спецификации УВМ (A=21)."""
        if offset is None:
            raise VMError("ADD требует смещение B")
        base_address = self._pop_stack()
        target_address = base_address + offset
        self._check_address(target_address)
        result = base_address + self.data_memory[target_address]
        self.stack.append(result)