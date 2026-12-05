# Member 3: Byte memory, data cache and load/store buffers

One primary owner: assign yourself before starting. Estimated effort from the team plan: 7-10 hours. Include module tests, integration and a report section.

## Ownership and starting point

Own `simulator/memory/memory.py`, `simulator/memory/cache.py` and `simulator/memory/load_store.py`. Shared reset already supplies bytearray memory, invalid cache slots and configured buffers. Implement the helper interfaces from `docs/architecture.md`; add any jointly agreed service/timer interface needed by both engines.

## Work

- Implement byte-addressable typed LW/LD/L.S/L.D and SW/SD/S.S/S.D, effective addresses and bounds checking.
- Use little-endian signed integer widths 4/8 and IEEE floating widths 4/8; handle overlapping accesses and block boundaries.
- Implement an initially empty fully associative data cache, configurable capacity/block size/hit latency/miss penalty, LRU replacement and documented write-through/write-allocate.
- Count hit latency plus miss penalty once per missing block; process all blocks touched by an access. Share one memory-service resource in the initial policy.
- Implement buffer lifecycle, base/data readiness, per-access timers and conservative ordering for older unresolved addresses.
- Preserve RAW/WAR/WAW ordering for overlapping byte ranges; stores cannot change architectural state on an unresolved predicted path.

## Acceptance criteria

- [ ] All eight memory opcodes round-trip correctly; adjacent bytes retain their values and invalid ranges fail clearly.
- [ ] Cache starts empty after each reset; first access misses and a later same-block access hits.
- [ ] Capacity eviction follows LRU; dirty/stale data cannot appear with the chosen write policy.
- [ ] Configured timing, repeated ticks and accesses crossing block boundaries do not double-count lookups or penalties.
- [ ] Older store -> load, older load -> store and older store -> store conflicts preserve order, including distinct start addresses with overlapping widths.
- [ ] Different non-overlapping ranges do not stall solely because their addresses differ within one cache block; unknown older addresses block conservatively.
- [ ] Both engines use the same memory/cache service API; snapshot cache/memory/buffers reflect actual values and activity.
- [ ] Add behavioral tests for typed access, bounds, cache hit/miss/eviction, timing and address conflicts; document addressing/replacement/write policies.

## Dependencies and references

Begin with byte encoding/cache tests independently. Coordinate scheduling with Member 1, operand wakeup with Member 2, wrong-path protection with Member 4 and reuse with Member 5. References: official brief pp.1 and 3; Lectures 11-12 slides 17, 23-24; Lecture 13 slides 25-34. Consult `docs/architecture.md` for the proposed timing policy.
