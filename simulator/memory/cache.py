"""Member 3: fully associative data cache, initially invalid, with LRU replacement."""
from dataclasses import dataclass
from simulator.config import SimulationConfig
from simulator.models import SimulationState


@dataclass(frozen=True)
class CacheAccess:
    latency: int
    hit: bool
    block_addresses: tuple[int, ...]


def access(state: SimulationState, config: SimulationConfig,
           address: int, width: int, *, is_write: bool = False) -> CacheAccess:
    """Process each touched block once; caller counts returned latency once."""
    raise NotImplementedError("Member 3: cache fill, LRU, write-through/write-allocate and timing")
