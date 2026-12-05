"""Member 3: typed access to shared byte-addressable memory."""


def read_value(memory: bytearray, address: int, opcode: str) -> int | float:
    raise NotImplementedError("Member 3: bounds-checked little-endian LW/LD/L.S/L.D decoding")


def write_value(memory: bytearray, address: int, opcode: str, value: int | float) -> None:
    raise NotImplementedError("Member 3: bounds-checked SW/SD/S.S/S.D encoding")
