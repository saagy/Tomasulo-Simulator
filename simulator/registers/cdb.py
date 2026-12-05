"""Member 2: one CDB winner per cycle, wakeup, write-back and station release."""
from simulator.models import CDBResult, SimulationState


def arbitrate(requests: list[CDBResult], cycle: int) -> CDBResult | None:
    """Choose oldest dynamic_id among results completed before this cycle."""
    raise NotImplementedError("Member 2: choose one eligible result; retain other requests")


def broadcast(state: SimulationState, result: CDBResult) -> None:
    raise NotImplementedError("Member 2: wake matching tags and update only matching Qi registers")
