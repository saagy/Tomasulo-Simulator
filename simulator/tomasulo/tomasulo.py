"""Member 1: Tomasulo clock, FIFO issue and execution (team issue 1)."""
from simulator.engine import BaseEngine
from simulator.models import SimulationMode, SimulationState


class TomasuloEngine(BaseEngine):
    mode = SimulationMode.TOMASULO

    def stepCycle(self) -> SimulationState:
        if self._state.halted:
            return self.snapshot()
        raise NotImplementedError("Member 1: implement Tomasulo cycle transitions; see docs/architecture.md")
