# Member 5: Regular pipeline and integration testing

One primary owner: assign yourself before starting. Estimated effort from the team plan: 6-9 hours. Other owners remain responsible for their module tests; coordinate the combined suite and contribute your report section.

## Ownership and starting point

Own `simulator/pipeline/pipeline.py` and integration tests in `tests/`. Both engines already implement initial state/reset/snapshot using BaseEngine. The pipeline state has IF/ID/EX/MEM/WB occupancy slots. Starter tests verify interfaces only, not simulator completeness.

## Work

- Implement a regular in-order five-stage pipeline with configured multicycle operations, data/structural/control hazards and explicit stalls.
- Document forwarding, branch resolution and stage occupancy behavior; reuse parser, numeric semantics, memory/cache and predictor logic.
- Expose the same stepCycle/reset/snapshot API for mode switching and GUI rendering.
- Build integration tests for RAW/WAR/WAW, structural stalls, CDB contention in Tomasulo, loops, branch recovery, cache and memory conflicts.
- Compare final architectural values across both modes with identical initial states and explain differing cycle counts.

## Acceptance criteria

- [ ] IF/ID/EX/MEM/WB advance correctly, in order, without overwriting occupied stages or losing stalled instructions.
- [ ] Configured execution/cache latencies and branch decisions affect timing; forwarding/stall decisions are covered by meaningful tests.
- [ ] Both modes finish the official loop with doubles `[3,5,7,9]` at byte addresses 0,8,16,24 from initial `[1,2,3,4]`, F4=2, F6=1, and R1=32.
- [ ] A mixed hazard program, cache eviction program, conflicting-access program and branch-misprediction program match final registers/memory across modes.
- [ ] Snapshot histories and cycle counts are deterministic; reset clears all in-flight state and restores an empty cache.
- [ ] CI runs tests; assertions verify behavior rather than merely checking that methods return.
- [ ] Record reproducible test initial values/results, pipeline choices and both-mode cycle comparisons in the report.

## Dependencies and references

Begin pipeline scheduling/unit fixtures and test scenarios now; finish integration as Members 1-4 land. Coordinate stage visualization with Member 6. References: official brief p.2; earlier pipeline lectures (not supplied); Lectures 11-12 slides 38-60 as a Tomasulo reference with matched assumptions. See `docs/architecture.md` and `docs/references.md` for acceptance values and timing caveats.
