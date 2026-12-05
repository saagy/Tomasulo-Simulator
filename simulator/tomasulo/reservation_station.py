"""Member 1: allocation/release helpers. Shared record is in simulator/models.py."""
from simulator.models import ReservationStation


def find_free(stations: list[ReservationStation], kind: str) -> ReservationStation | None:
    return next((station for station in stations if station.kind == kind and not station.busy), None)
