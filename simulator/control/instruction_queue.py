"""Member 4: fetch, predicted-path queueing, branch resolution and flush."""
from simulator.models import BranchState, SimulationState


def resolve_branch(state: SimulationState, branch: BranchState,
                   actual_taken: bool, actual_next_pc: int) -> None:
    raise NotImplementedError("Member 4: update predictor, remove younger work and restore valid tags")
