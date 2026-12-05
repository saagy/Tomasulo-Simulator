"""Shared data contracts. None means no pending producer / no recorded cycle."""
from dataclasses import dataclass, field
from enum import Enum

Number = int | float


class SimulationMode(str, Enum):
    TOMASULO = "tomasulo"
    PIPELINE = "pipeline"


@dataclass(frozen=True)
class Instruction:
    index: int  # static instruction index, also the PC unit
    opcode: str
    operands: tuple[str, ...]
    source_line: int
    text: str


@dataclass(frozen=True)
class Program:
    instructions: tuple[Instruction, ...] = ()
    labels: dict[str, int] = field(default_factory=dict)


@dataclass
class InstructionStatus:
    dynamic_id: int  # unique across loop iterations
    instruction_index: int
    issue: int | None = None
    execution_start: int | None = None
    execution_complete: int | None = None
    write_result: int | None = None
    flushed: bool = False


@dataclass
class Register:
    name: str
    value: Number = 0
    qi: str | None = None


@dataclass
class ReservationStation:
    tag: str
    kind: str
    busy: bool = False
    op: str | None = None
    dynamic_id: int | None = None
    vj: Number | None = None
    vk: Number | None = None
    qj: str | None = None
    qk: str | None = None
    a: int | None = None
    remaining: int | None = None
    ready_since: int | None = None
    result: Number | None = None


@dataclass
class LoadBuffer:
    tag: str
    busy: bool = False
    dynamic_id: int | None = None
    op: str | None = None
    address: int | None = None
    width: int = 0
    base_value: int | None = None
    base_tag: str | None = None
    offset: int = 0
    remaining: int | None = None
    result: Number | None = None


@dataclass
class StoreBuffer:
    tag: str
    busy: bool = False
    dynamic_id: int | None = None
    op: str | None = None
    address: int | None = None
    width: int = 0
    base_value: int | None = None
    base_tag: str | None = None
    offset: int = 0
    value: Number | None = None
    q: str | None = None
    remaining: int | None = None


@dataclass
class CacheBlock:
    slot: int
    valid: bool = False
    block_address: int | None = None  # aligned byte address
    data: bytes = b""
    last_used: int = 0


@dataclass(frozen=True)
class CDBResult:
    tag: str
    value: Number
    dynamic_id: int
    completed_cycle: int


@dataclass
class BranchState:
    dynamic_id: int
    branch_pc: int
    predicted_taken: bool
    predicted_next_pc: int
    saved_tags: dict[str, str | None] = field(default_factory=dict)


@dataclass
class SimulationState:
    mode: SimulationMode
    cycle: int = 0
    pc: int = 0
    halted: bool = False
    integer_registers: dict[str, Register] = field(default_factory=dict)
    floating_registers: dict[str, Register] = field(default_factory=dict)
    stations: list[ReservationStation] = field(default_factory=list)
    load_buffers: list[LoadBuffer] = field(default_factory=list)
    store_buffers: list[StoreBuffer] = field(default_factory=list)
    cache: list[CacheBlock] = field(default_factory=list)
    memory: bytearray = field(default_factory=bytearray)
    instruction_queue: list[int] = field(default_factory=list)  # static indices
    instruction_status: list[InstructionStatus] = field(default_factory=list)
    cdb: CDBResult | None = None
    pending_branch: BranchState | None = None
    predictor: dict[int, int] = field(default_factory=dict)  # PC -> counter 0..3
    pipeline_stages: dict[str, int | None] = field(default_factory=dict)  # dynamic IDs
    events: list[str] = field(default_factory=list)
