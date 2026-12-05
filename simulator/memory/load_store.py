"""Member 3: effective addresses, memory ordering, buffers and access timers."""
from simulator.models import SimulationState


ACCESS_WIDTHS = {"LW": 4, "LD": 8, "L.S": 4, "L.D": 8,
                 "SW": 4, "SD": 8, "S.S": 4, "S.D": 8}


def ranges_overlap(address_a: int, width_a: int, address_b: int, width_b: int) -> bool:
    return address_a < address_b + width_b and address_b < address_a + width_a


def can_access(state: SimulationState, dynamic_id: int, address: int,
               width: int, *, is_store: bool) -> bool:
    raise NotImplementedError("Member 3: check older conflicting accesses, including unknown addresses")
