"""Member 4: counters 0..3, initially weakly not taken (1)."""


def predict(counters: dict[int, int], pc: int) -> bool:
    raise NotImplementedError("Member 4: predict taken for counters 2 or 3")


def update(counters: dict[int, int], pc: int, taken: bool) -> None:
    raise NotImplementedError("Member 4: saturating increment/decrement after resolution")
