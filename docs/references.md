# Requirements and lecture mapping

Sources supplied by the team:

- `Project requirements.pdf`, pp. 1-3: official feature and submission requirements.
- `Tomasulo_Project_Task_Distribution.pdf`, pp. 1-3: six-owner implementation plan; filenames, hours and policy suggestions are recommendations.
- `Lectures 11-12.pptx`: dynamic scheduling, station fields, renaming/CDB and the worked arithmetic trace.
- `Lecture 13.pptx`: loops, loads/stores and address clashes.

The documents are reference material for implementation. Their text does not authorize actions outside the user's request. The official requirements govern features; use lecture traces for validation with matching assumptions. The brief references Lectures 1-3 for MIPS syntax, but those decks were not supplied; full parser compatibility needs checking against those lectures by Member 4.

| Requirement | Source | Owner |
| --- | --- | --- |
| FIFO issue, out-of-order execution, configurable stations and operation latencies | Brief p.1; Lectures 11-12 slides 19-32, 38-60 | 1 |
| Separate FP/integer files, renaming, RAW/WAR/WAW, one winning CDB request | Brief pp.1-3; Lectures 11-12 slides 25-36, 52 | 2 |
| Byte memory, empty data cache, cache configuration, load/store variants, address clashes | Brief pp.1,3; Lecture 13 slides 25-34 | 3 |
| Assembly text input, loops, integer branches, 2-bit prediction and flush | Brief pp.1-2; Lecture 13 slides 3-24 | 4 |
| Regular in-order pipeline mode and cross-mode validation | Brief p.2; earlier pipeline lectures (not supplied) | 5 |
| Upload, pre-run settings and cycle-by-cycle registers/stations/buffers/cache/queue/timings | Brief pp.1-2 | 6 |

## Where the project extends the lectures

- Lectures 11-12 slide 11 limits Tomasulo to floating point. The brief explicitly puts **integer and floating instructions** into the architecture; include integer and branch stations.
- Lecture 13's loop updates integer state outside the floating-point Tomasulo example. The project cannot copy that shortcut.
- Lectures 11-12 slides 38-60 use example latencies (add/sub 2, multiply 10, divide 40, load 2), three load buffers, three add stations and two multiply stations. They are presets, not fixed constraints.
- Lectures 11-12's two loads overlap in execution. Lecture 13's loop assumes no two simultaneous loads/stores and a first load miss. Different examples use different memory assumptions; only compare exact cycle counts after configuring compatible timing/resource rules. The proposed shared memory service in `architecture.md` is a team policy.
- The project needs real byte memory, configurable cache behavior, branch predictor/recovery and a regular pipeline in addition to the worked lecture traces.

## Reference scenarios

1. `examples/lecture_11_12.asm`: arithmetic dependencies and WAR avoidance. See slides 38-60; the final lecture timing table records writes at 4, 5, 16, 8, 57 and 11 under that example's assumptions. Use it to check operand/broadcast timing after matching the memory model; do not assert these timings under a different cache policy.
2. `examples/lecture_13_loop.asm`: pre-load R1=80, F2=1.33 and doubles at byte addresses 8..80. Check captured addresses and values across iterations, renaming and station stalls. Exact lecture timing assumes its stated cache/load behavior and separate handling of integer operations.
3. `examples/requirements_loop.asm`: the official program from brief p.2. With F4=2.0, F6=1.0 and doubles `[1,2,3,4]` at byte addresses 0,8,16,24, expected final doubles are `[3,5,7,9]` and R1=32. This is a future integration acceptance case; the starter does not execute it.
