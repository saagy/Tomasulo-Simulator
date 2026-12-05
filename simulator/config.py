"""Shared configuration. Defaults are examples, not fixed project requirements."""
from dataclasses import dataclass, field


FP_OPS = ("ADD.S", "ADD.D", "SUB.S", "SUB.D", "MUL.S", "MUL.D", "DIV.S", "DIV.D")
LOAD_OPS = ("LW", "LD", "L.S", "L.D")
STORE_OPS = ("SW", "SD", "S.S", "S.D")
BRANCH_OPS = ("BEQ", "BNE", "BEQZ", "BNEZ")
INTEGER_OPS = ("ADDI", "SUBI")
SUPPORTED_OPS = FP_OPS + LOAD_OPS + STORE_OPS + BRANCH_OPS + INTEGER_OPS


def default_latencies() -> dict[str, int]:
    return {op: (40 if op.startswith("DIV.") else 10 if op.startswith("MUL.") else 2)
            for op in SUPPORTED_OPS}


@dataclass
class SimulationConfig:
    latencies: dict[str, int] = field(default_factory=default_latencies)
    add_stations: int = 3
    mul_stations: int = 2
    integer_stations: int = 2
    branch_stations: int = 1
    load_buffers: int = 3
    store_buffers: int = 3
    cache_size: int = 128  # bytes
    block_size: int = 16   # bytes
    cache_hit_latency: int = 1
    cache_miss_penalty: int = 8
    memory_size: int = 1024  # bytes
    integer_registers: int = 32
    floating_registers: int = 32
    initial_integer_values: dict[str, int] = field(default_factory=dict)
    initial_floating_values: dict[str, float] = field(default_factory=dict)
    initial_memory: dict[int, int] = field(default_factory=dict)  # address -> byte

    def validate(self) -> None:
        for name in ("add_stations", "mul_stations", "integer_stations", "branch_stations",
                     "load_buffers", "store_buffers", "cache_size", "block_size",
                     "cache_hit_latency", "memory_size", "integer_registers", "floating_registers"):
            value = getattr(self, name)
            if type(value) is not int or value <= 0:
                raise ValueError(f"{name} must be a positive integer")
        if type(self.cache_miss_penalty) is not int or self.cache_miss_penalty < 0:
            raise ValueError("cache_miss_penalty must be a non-negative integer")
        if self.block_size & (self.block_size - 1):
            raise ValueError("block_size must be a power of two")
        if self.cache_size % self.block_size:
            raise ValueError("cache_size must be a multiple of block_size")
        if self.memory_size % self.block_size:
            raise ValueError("memory_size must be a multiple of block_size")
        if self.cache_size > self.memory_size:
            raise ValueError("cache_size cannot exceed memory_size")
        for op in SUPPORTED_OPS:
            if type(self.latencies.get(op)) is not int or self.latencies[op] <= 0:
                raise ValueError(f"Missing or invalid execution latency for {op}")
        for prefix, count, values in (
            ("R", self.integer_registers, self.initial_integer_values),
            ("F", self.floating_registers, self.initial_floating_values),
        ):
            for name, value in values.items():
                if name not in {f"{prefix}{i}" for i in range(count)}:
                    raise ValueError(f"Unknown initial register {name}")
                if prefix == "R" and type(value) is not int:
                    raise ValueError(f"{name} must contain an integer")
                if prefix == "F" and type(value) not in (int, float):
                    raise ValueError(f"{name} must contain a number")
        if self.initial_integer_values.get("R0", 0) != 0:
            raise ValueError("R0 is fixed at zero")
        for address, value in self.initial_memory.items():
            if type(address) is not int or not 0 <= address < self.memory_size:
                raise ValueError(f"Invalid initial byte address {address}")
            if type(value) is not int or not 0 <= value <= 255:
                raise ValueError(f"Memory at {address} must be a byte (0..255)")
