"""Member 2: dependency readiness; Member 3 owns memory address conflicts."""
from simulator.models import ReservationStation


def operands_ready(station: ReservationStation) -> bool:
    raise NotImplementedError("Member 2: check required operands and Qj/Qk, including branch operands")
