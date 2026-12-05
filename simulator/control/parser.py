"""Starter parser with opcode/arity and label checks. Member 4 owns full validation."""
import re
from pathlib import Path
from simulator.config import BRANCH_OPS, FP_OPS, INTEGER_OPS, LOAD_OPS, STORE_OPS, SUPPORTED_OPS
from simulator.models import Instruction, Program


class ParseError(ValueError):
    pass


def parse_program(text: str) -> Program:
    instructions: list[Instruction] = []
    labels: dict[str, int] = {}
    for line_number, raw in enumerate(text.splitlines(), 1):
        # '#' prefixes MIPS immediates, so comments use ';' or '//'.
        line = raw.split(";", 1)[0].split("//", 1)[0].strip()
        if not line:
            continue
        while match := re.match(r"^([A-Za-z_][A-Za-z0-9_]*):\s*", line):
            label = match.group(1)
            if label in labels:
                raise ParseError(f"Line {line_number}: duplicate label {label}")
            labels[label] = len(instructions)
            line = line[match.end():]
        if not line:
            continue
        parts = line.split(None, 1)
        opcode = parts[0].upper()
        if opcode not in SUPPORTED_OPS:
            raise ParseError(f"Line {line_number}: unsupported opcode {opcode}")
        operands = tuple(p.strip() for p in parts[1].split(",")) if len(parts) == 2 else ()
        expected = 3 if opcode in FP_OPS + INTEGER_OPS + ("BEQ", "BNE") else 2
        if len(operands) != expected or not all(operands):
            raise ParseError(f"Line {line_number}: {opcode} expects {expected} comma-separated operands")
        # Labels preserve case; all register/address/immediate tokens normalize to upper case.
        operands = tuple(p if opcode in BRANCH_OPS and i == len(operands) - 1 else p.upper()
                         for i, p in enumerate(operands))
        if opcode in LOAD_OPS + STORE_OPS and not re.fullmatch(r"[+-]?\d+\s*\(\s*R\d+\s*\)", operands[1]):
            raise ParseError(f"Line {line_number}: expected offset(Rn) memory operand")
        instructions.append(Instruction(len(instructions), opcode, operands, line_number, line))
    for instruction in instructions:
        if instruction.opcode in BRANCH_OPS and instruction.operands[-1] not in labels:
            raise ParseError(f"Line {instruction.source_line}: unknown label {instruction.operands[-1]}")
    return Program(tuple(instructions), labels)


def parse_file(path: str | Path) -> Program:
    return parse_program(Path(path).read_text(encoding="utf-8-sig"))
