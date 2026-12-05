"""Member 5: regular in-order pipeline and integration tests (team issue 5)."""
from simulator.engine import BaseEngine
from simulator.models import SimulationMode, SimulationState


class PipelineEngine(BaseEngine):
    mode = SimulationMode.PIPELINE

    def stepCycle(self) -> SimulationState:
        if self._state.halted:
            return self.snapshot()
        raise NotImplementedError("Member 5: implement IF/ID/EX/MEM/WB cycle transitions")
