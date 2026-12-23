"""A tiny interpreter for a documented subset of AGC fixed-fixed instructions."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path

WORD_BITS = 15
WORD_MASK = (1 << WORD_BITS) - 1
SIGN_BIT = 1 << (WORD_BITS - 1)

INSTRUCTIONS = {
    "AD",
    "CA",
    "CCS",
    "CS",
    "HALT",
    "INCR",
    "MASK",
    "NOOP",
    "TC",
    "TCF",
    "TS",
    "XCH",
}
DIRECTIVES = {"OCT"}
MEMORY_INSTRUCTIONS = {"AD", "CA", "CCS", "CS", "INCR", "MASK", "TS", "XCH"}
BRANCH_INSTRUCTIONS = {"TC", "TCF"}


def encode_word(value: int) -> int:
    """Encode an integer in 15-bit one's-complement form."""
    if not -(SIGN_BIT - 1) <= value <= SIGN_BIT - 1:
        raise ValueError(f"value is outside the AGC word range: {value}")
    return value if value >= 0 else (~-value) & WORD_MASK


def decode_word(word: int) -> int:
    """Decode a 15-bit one's-complement word."""
    word &= WORD_MASK
    return -((~word) & WORD_MASK) if word & SIGN_BIT else word


def add_words(left: int, right: int) -> int:
    """Add encoded words using one's-complement end-around carry."""
    total = (left & WORD_MASK) + (right & WORD_MASK)
    total = (total & WORD_MASK) + (total >> WORD_BITS)
    return total & WORD_MASK


@dataclass(frozen=True)
class Instruction:
    op: str
    operand: str | None
    line_number: int


@dataclass(frozen=True)
class Program:
    cells: tuple[Instruction | None, ...]
    labels: dict[str, int]
    data: dict[int, int]

    @classmethod
    def assemble(cls, source: str) -> Program:
        cells: list[Instruction | None] = []
        labels: dict[str, int] = {}
        data: dict[int, int] = {}

        for line_number, raw_line in enumerate(source.splitlines(), start=1):
            line = raw_line.split("#", 1)[0].strip()
            if not line:
                continue

            fields = line.split()
            first = fields[0].upper()
            if first in INSTRUCTIONS or first in DIRECTIVES:
                label = None
                op = first
                args = fields[1:]
            else:
                if len(fields) < 2:
                    raise ValueError(f"line {line_number}: expected an operation")
                label = fields[0].upper()
                op = fields[1].upper()
                args = fields[2:]

            if label is not None:
                if label in labels:
                    raise ValueError(f"line {line_number}: duplicate label {label}")
                labels[label] = len(cells)

            if op not in INSTRUCTIONS | DIRECTIVES:
                raise ValueError(f"line {line_number}: unsupported operation {op}")
            if op == "OCT":
                if len(args) != 1:
                    raise ValueError(f"line {line_number}: OCT expects one octal word")
                try:
                    word = int(args[0], 8)
                except ValueError as exc:
                    raise ValueError(
                        f"line {line_number}: invalid octal word {args[0]}"
                    ) from exc
                if not 0 <= word <= WORD_MASK:
                    raise ValueError(f"line {line_number}: OCT word exceeds 15 bits")
                data[len(cells)] = word
                cells.append(None)
                continue

            expected_operands = 0 if op in {"HALT", "NOOP"} else 1
            if len(args) != expected_operands:
                raise ValueError(
                    f"line {line_number}: {op} expects {expected_operands} operand(s)"
                )
            operand = args[0].upper() if args else None
            cells.append(Instruction(op, operand, line_number))

        for cell in cells:
            if cell is None or cell.operand is None:
                continue
            if cell.op in MEMORY_INSTRUCTIONS:
                if cell.operand not in labels:
                    raise ValueError(
                        f"line {cell.line_number}: unknown label {cell.operand}"
                    )
                if labels[cell.operand] not in data:
                    raise ValueError(
                        f"line {cell.line_number}: {cell.operand} is not data"
                    )
            elif cell.op in BRANCH_INSTRUCTIONS:
                if cell.operand == "Q" and cell.op == "TC":
                    continue
                if cell.operand not in labels:
                    raise ValueError(
                        f"line {cell.line_number}: unknown label {cell.operand}"
                    )
                if labels[cell.operand] in data:
                    raise ValueError(
                        f"line {cell.line_number}: {cell.operand} is not an instruction"
                    )

        return cls(tuple(cells), labels, data)


class AGC:
    """Execute the small instruction subset supported by this project."""

    def __init__(self, program: Program, entry: str = "START") -> None:
        if entry.upper() not in program.labels:
            raise ValueError(f"unknown entry point: {entry}")
        self.program = program
        self.pc = program.labels[entry.upper()]
        self.a = 0
        self.q = 0
        self.memory = dict(program.data)
        self.halted = False
        self.steps = 0

    def read(self, label: str) -> int:
        address = self._address(label)
        if address not in self.memory:
            raise ValueError(f"{label} is not a data word")
        return decode_word(self.memory[address])

    def run(self, max_steps: int = 10_000) -> AGC:
        while not self.halted:
            if self.steps >= max_steps:
                raise RuntimeError(f"execution exceeded {max_steps} instructions")
            if not 0 <= self.pc < len(self.program.cells):
                raise RuntimeError(f"program counter out of range: {self.pc}")
            instruction = self.program.cells[self.pc]
            if instruction is None:
                raise RuntimeError(f"program counter points to data: {self.pc}")
            self._step(instruction)
            self.steps += 1
        return self

    def _step(self, instruction: Instruction) -> None:
        next_pc = self.pc + 1
        operand = instruction.operand

        if instruction.op == "HALT":
            self.halted = True
        elif instruction.op == "NOOP":
            pass
        elif instruction.op == "CA":
            self.a = self._raw(operand or "")
        elif instruction.op == "AD":
            self.a = add_words(self.a, self._raw(operand or ""))
        elif instruction.op == "CS":
            self.a = (~self._raw(operand or "")) & WORD_MASK
        elif instruction.op == "CCS":
            raw_value = self._raw(operand or "")
            self.a = encode_word(abs(decode_word(raw_value)) - 1)
            if raw_value == 0:
                next_pc += 1
            elif raw_value == WORD_MASK:
                next_pc += 3
            elif raw_value & SIGN_BIT:
                next_pc += 2
        elif instruction.op == "INCR":
            address = self._address(operand or "")
            self.memory[address] = add_words(self.memory[address], encode_word(1))
        elif instruction.op == "MASK":
            self.a &= self._raw(operand or "")
        elif instruction.op == "TS":
            self.memory[self._address(operand or "")] = self.a
            self.a = 0
        elif instruction.op == "XCH":
            address = self._address(operand or "")
            self.memory[address], self.a = self.a, self.memory[address]
        elif instruction.op in {"TC", "TCF"}:
            if instruction.op == "TC" and operand != "Q":
                self.q = next_pc
            next_pc = self.q if operand == "Q" else self._address(operand or "")
        else:
            raise RuntimeError(f"unsupported operation: {instruction.op}")

        self.pc = next_pc

    def _raw(self, label: str) -> int:
        address = self._address(label)
        if address not in self.memory:
            raise ValueError(f"{label} is not a data word")
        return self.memory[address]

    def _address(self, label: str) -> int:
        try:
            return self.program.labels[label.upper()]
        except KeyError as exc:
            raise ValueError(f"unknown label: {label}") from exc


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("program", type=Path, help="path to a small AGC assembly file")
    parser.add_argument("--entry", default="START", help="entry-point label (default: START)")
    args = parser.parse_args()

    program = Program.assemble(args.program.read_text(encoding="utf-8"))
    machine = AGC(program, args.entry).run()
    print(
        f"Stopped after {machine.steps} instructions; "
        f"A={decode_word(machine.a)}, Q={machine.q}"
    )
    for label, address in program.labels.items():
        if address in machine.memory:
            print(f"{label} = {decode_word(machine.memory[address])}")


if __name__ == "__main__":
    main()
