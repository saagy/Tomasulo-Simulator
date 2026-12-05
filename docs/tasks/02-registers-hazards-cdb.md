# Member 2: Register files, hazards and common data bus

One primary owner: assign yourself before starting. Estimated effort from the team plan: 6-9 hours. Include module tests, integration and a report section.

## Ownership and starting point

Own `simulator/registers/registers.py`, `simulator/registers/hazards.py` and `simulator/registers/cdb.py`. Use the existing Register, ReservationStation, buffer and CDBResult records in `simulator/models.py`. Register initialization already lives in the shared engine lifecycle; extend it compatibly as needed.

## Work

- Implement separate integer and floating register access, preloaded values and immutable-zero R0 semantics.
- Implement operand capture and renaming with Qi/Qj/Qk/Vj/Vk; distinguish available zero values from missing values.
- Broadcast tagged results to every waiting station/buffer/base operand and only registers whose current Qi matches.
- Arbitrate one CDB publisher per cycle using the oldest eligible dynamic ID; retain losing completed results without re-executing them.
- Coordinate the write-result cycle and resource release with Member 1. Coordinate tag reconstruction after a branch flush with Member 4.

## Acceptance criteria

- [ ] RAW chains wait for producers; a consumer first executes in the cycle after wakeup.
- [ ] WAR preserves source values captured before a younger overwrite.
- [ ] WAW prevents an older completion from overwriting a newer destination mapping/value.
- [ ] Sources are captured before destination rename, including `ADD.D F2,F2,F6` and ADDI on the same source/destination.
- [ ] Simultaneous completed results produce exactly one broadcast; losing requests remain pending and eventually publish.
- [ ] Stores waiting for data and loads/stores waiting for base registers wake correctly.
- [ ] Tag reuse and branch recovery cannot wake the wrong consumer or leave stale Qi entries.
- [ ] Add behavioral tests for RAW/WAR/WAW, zero operands, integer/FP files, R0, two CDB contenders and reused tags; document arbitration/release.

## Dependencies and references

Can begin immediately using shared state fixtures. Coordinate with Members 1, 3 and 4. Read `docs/architecture.md`. References: official brief pp.1-3; Lectures 11-12 slides 25-36, 48-52 and 57-60; Lecture 13 slides 11-12 for repeated destinations across iterations.
