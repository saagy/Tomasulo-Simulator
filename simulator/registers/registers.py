"""Member 2: operand capture, renaming and conditional register write-back."""
from simulator.models import Number, SimulationState


def read_operand(state: SimulationState, name: str) -> tuple[Number | None, str | None]:
    """Return (value, None) when valid or (None, producer_tag) when pending."""
    raise NotImplementedError("Member 2: read from the correct register file and inspect Qi")


def rename(state: SimulationState, name: str, producer_tag: str) -> None:
    raise NotImplementedError("Member 2: rename destination; keep R0 fixed at zero")
