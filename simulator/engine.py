"""Common lifecycle for both engines; owners implement their cycle transitions."""
from abc import ABC, abstractmethod
from copy import deepcopy
from simulator.config import SimulationConfig
from simulator.models import (CacheBlock, LoadBuffer, Program, Register, ReservationStation,
                    SimulationMode, SimulationState, StoreBuffer)


class BaseEngine(ABC):
    mode: SimulationMode

    def __init__(self, program: Program, config: SimulationConfig | None = None):
        self.program = deepcopy(program)
        self.config = deepcopy(config if config is not None else SimulationConfig())
        self.config.validate()
        self.reset()

    def reset(self) -> SimulationState:
        cfg = self.config
        state = SimulationState(mode=self.mode, halted=not self.program.instructions)
        state.integer_registers = {
            f"R{i}": Register(f"R{i}", cfg.initial_integer_values.get(f"R{i}", 0))
            for i in range(cfg.integer_registers)
        }
        state.floating_registers = {
            f"F{i}": Register(f"F{i}", float(cfg.initial_floating_values.get(f"F{i}", 0)))
            for i in range(cfg.floating_registers)
        }
        if self.mode == SimulationMode.TOMASULO:
            for prefix, kind, size in (("A", "add", cfg.add_stations),
                                       ("M", "mul", cfg.mul_stations),
                                       ("I", "integer", cfg.integer_stations),
                                       ("B", "branch", cfg.branch_stations)):
                state.stations.extend(ReservationStation(f"{prefix}{i + 1}", kind)
                                      for i in range(size))
            state.load_buffers = [LoadBuffer(f"L{i + 1}") for i in range(cfg.load_buffers)]
            state.store_buffers = [StoreBuffer(f"S{i + 1}") for i in range(cfg.store_buffers)]
        else:
            state.pipeline_stages = dict.fromkeys(("IF", "ID", "EX", "MEM", "WB"))
        state.cache = [CacheBlock(i) for i in range(cfg.cache_size // cfg.block_size)]
        state.memory = bytearray(cfg.memory_size)
        for address, value in cfg.initial_memory.items():
            state.memory[address] = value
        state.instruction_queue = list(range(len(self.program.instructions)))
        self._state = state
        return self.snapshot()

    def snapshot(self) -> SimulationState:
        """Return a detached copy so the GUI cannot mutate the running engine."""
        return deepcopy(self._state)

    @abstractmethod
    def stepCycle(self) -> SimulationState:
        """Advance exactly one cycle and return a detached end-of-cycle snapshot."""
        raise NotImplementedError

    def step_cycle(self) -> SimulationState:
        return self.stepCycle()


def create_engine(mode: SimulationMode | str, program: Program,
                  config: SimulationConfig | None = None) -> BaseEngine:
    selected = SimulationMode(mode)
    if selected == SimulationMode.TOMASULO:
        from simulator.tomasulo.tomasulo import TomasuloEngine
        return TomasuloEngine(program, config)
    from simulator.pipeline.pipeline import PipelineEngine
    return PipelineEngine(program, config)
