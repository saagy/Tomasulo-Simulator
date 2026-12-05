"""Reservation-station allocation and execution semantics."""
from collections.abc import Iterable
from dataclasses import fields
from math import copysign, inf
from operator import add, mul, sub, truediv
from struct import pack, unpack

from simulator.config import BRANCH_OPS, FP_OPS, INTEGER_OPS
from simulator.models import Number, ReservationStation


def station_kind(opcode: str) -> str:
    if opcode in INTEGER_OPS:
        return "integer"
    if opcode in BRANCH_OPS:
        return "branch"
    if opcode in FP_OPS:
        return "add" if opcode.startswith(("ADD.", "SUB.")) else "mul"
    raise ValueError(f"No reservation station for {opcode}")


def find_free(stations: Iterable[ReservationStation], kind: str) -> ReservationStation | None:
    return next(
        (station for station in stations if station.kind == kind and not station.busy), None,
    )


def release(station: ReservationStation) -> None:
    """Free a station after branch resolution or a flush."""
    empty = ReservationStation(station.tag, station.kind)
    for field in fields(empty):
        setattr(station, field.name, getattr(empty, field.name))


_FP_OPERATIONS = {"ADD": add, "SUB": sub, "MUL": mul, "DIV": truediv}
_INT_SIGN_BIT = 1 << 63


def _binary32(value: float) -> float:
    try:
        return unpack("<f", pack("<f", value))[0]
    except OverflowError:
        return copysign(inf, value)


def execute(opcode: str, left: Number, right: Number) -> Number:
    if opcode in INTEGER_OPS:
        value = left + right if opcode == "ADDI" else left - right
        return (value + _INT_SIGN_BIT) % (2 * _INT_SIGN_BIT) - _INT_SIGN_BIT
    if opcode in BRANCH_OPS:
        equal = left == right
        return int(equal if opcode in ("BEQ", "BEQZ") else not equal)

    operation, precision = opcode.split(".")
    left, right = float(left), float(right)
    if precision == "S":
        left, right = _binary32(left), _binary32(right)
    if operation == "DIV" and right == 0:
        raise ValueError(f"Division by zero in {opcode}")
    result = _FP_OPERATIONS[operation](left, right)
    return _binary32(result) if precision == "S" else result
