# Member 1: Tomasulo core engine and reservation stations

One primary owner: assign yourself before starting. Estimated effort from the team plan: 7-10 hours. Everyone also tests, integrates and contributes to the report.

## Ownership and starting point

Own `simulator/tomasulo/tomasulo.py` and `simulator/tomasulo/reservation_station.py`. Extend `BaseEngine` in `simulator/engine.py`; reuse `simulator/models.py` and `SimulationConfig`. The starter already constructs configured resources and provides reset/snapshot. `stepCycle()` intentionally remains unimplemented.

## Work

- Implement the clock and cycle transitions, single FIFO issue, structural stalls and independent out-of-order execution.
- Support FP add/sub and mul/div, integer ADDI/SUBI and branch-station scheduling. Integer instructions must enter the architecture even though the lecture treats them separately.
- Capture source values/tags before destination renaming. Manage configurable station counts, instruction latencies and unique dynamic IDs across loops.
- Coordinate execution completion, CDB candidates and release timing with Member 2; load/store service with Member 3; branch barriers/flush with Member 4.
- Record issue, execution-start, execution-complete and write-result cycles and useful stall events. Halt only when fetch and all in-flight work are finished.

## Acceptance criteria

- [ ] An independent younger operation can execute before an older dependent operation, while issue remains FIFO.
- [ ] Full stations stall the head instruction and all younger issue; resource reuse and operand wakeup follow the documented cycle rules.
- [ ] An operation with latency N executes exactly N cycles; it cannot execute in its issue cycle or publish in its completion cycle.
- [ ] FP and integer operations use configured resources/latencies, correct numeric semantics and stable dynamic timing records.
- [ ] Reset reproduces the initial state; returned snapshots cannot alter engine internals.
- [ ] Add behavioral tests for station-full stalls, dependency chains, independent execution, self-dependent destinations and halt/reset.
- [ ] Integrate the supplied lecture and official examples; document timing assumptions and update the report.

## Dependencies and references

Start now using shared records and helper stubs. Coordinate with Members 2/3/4; do not wait for GUI work. Read `docs/architecture.md` and `docs/references.md`. References: official brief p.1; Lectures 11-12 slides 19-36 and 38-60; Lecture 13 slides 18-22. The project requirements take priority over lecture-only simplifications.
