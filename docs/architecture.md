# Shared implementation contract

This document records initial team decisions. These are proposed simulator policies, not claims that the lectures or official brief prescribe every detail. Agree on changes in the relevant issue and update this document.

## Engine API and state

Both modes implement `BaseEngine(program, config)`, `stepCycle() -> SimulationState`, `reset() -> SimulationState`, and `snapshot() -> SimulationState`. `step_cycle()` is an alias. An engine owns a private copy of configuration/program and returns deep copies of state. The GUI must never implement scheduling, renaming or cache logic. The factory is `create_engine(mode, program, config)`.

`reset()` restores cycle 0, PC 0, configured register/memory values, an empty cache, empty stations/buffers, predictor counters and timing history. `halted` means no more fetchable or in-flight instructions; an empty program is immediately halted. Cycles start at 1. Record a unique increasing `dynamic_id` for every issued instruction, including loop iterations; the static instruction index is not a dynamic ID. PC and label targets are zero-based instruction indices, not byte addresses.

Model names are defined in `simulator/models.py`. Tags `A1..`, `M1..`, `I1..`, `B1..`, `L1..`, `S1..` identify resources; `None` in Qi/Qj/Qk means no producer (display as `0` or `-`). Tag reuse must wait for broadcast/release and must not strand old consumers. `remaining` counts execution cycles; `None` means not started and `0` means execution complete, still awaiting completion/write-result handling. Memory is a `bytearray`, not an array of doubles. Branch and pipeline records are shared so both modes can use the same GUI.

## Proposed cycle ordering (Members 1, 2, 3, 4 agree together)

1. Capture eligibility at the start of the cycle. An instruction issued or woken in cycle N first executes in N+1. A resource freed in N becomes issuable in N+1 (Lecture 13 slides 20-21).
2. Advance already executing instructions and start eligible ready instructions; no same-cycle execution/write-result. Each arithmetic station has its own functional unit, as Lectures 11-12 describe. Keep memory-port scheduling in Member 3's module.
3. Publish one result whose execution completed before this cycle, choosing the smallest dynamic ID among eligible candidates. Preserve other completed results for later cycles. Broadcast wakes every matching operand; update a register only when its Qi still matches the producer. Stores write memory through their own completion path and do not use CDB for a register result.
4. Resolve eligible branches, update predictor, and recover from any misprediction before issuing new work. Keep younger instructions blocked from execution while a branch is unresolved.
5. Issue at most one instruction from the FIFO head using start-of-cycle free resources. A full required station blocks all younger issue. Capture sources before renaming destinations (essential for `ADD.D F2,F2,F6`). Record cycle events and return an end-of-cycle snapshot.

These rules must be implemented using start-of-cycle eligibility, even if helper calls run in a different order. Read values available from a valid older broadcast in the issue phase without allowing a newly issued instruction to execute immediately. Resolve memory and branch eligibility consistently with the same rule.

## Memory and cache decisions (Member 3)

Byte addresses range from 0 to `memory_size - 1`. Use little-endian signed 32-bit LW/SW, signed 64-bit LD/SD, IEEE-754 binary32 L.S/S.S and binary64 L.D/S.D. Floating `.S` arithmetic should round to binary32; `.D` uses binary64. Integer register arithmetic uses signed 64-bit wraparound; R0 is always zero. Document division-by-zero and invalid-address handling with a simulator error rather than silently returning a result. Member 1 coordinates numeric semantics with Member 3.

Use a fully associative data-only cache, initially invalid, LRU replacement, write-through and write-allocate. Configuration defaults are examples and must stay editable before a run. Cache lookup/fill happens once per access, not once per timer tick. A hit costs hit latency; a miss costs hit latency + miss penalty. For an access spanning blocks, process touched blocks in ascending order and sum their latencies. Effective-address execution uses configured opcode latency and memory service adds the cache cost; do not add the cache cost twice. Validate this accounting with trace tests and document it in the report.

Start with one outstanding cache/memory service at a time, shared by loads/stores. Compute effective addresses in program order. A load waits for older stores with overlapping byte ranges; a store waits for older loads and stores with overlapping ranges. Unknown older addresses block conservatively. Cache-block sharing alone does not imply a data hazard: compare byte ranges. Preserve hazards until the older access has actually read/written its bytes. Consult Lecture 13 slides 26-34.

## Branch policy requiring TA confirmation (Member 4)

The brief requests a 2-bit predictor and flushing wrong-path issued instructions while also saying no speculation. Proposed interpretation from the supplied team plan: allow predicted-path issue/renaming but **block every younger instruction from execution**, effective-address/cache access, CDB publication and architectural updates until the older branch resolves. Support one unresolved branch at a time; a second branch at the queue head stalls issue until resolution. Branches use integer operands and configured branch-station latency.

Counters are indexed by static PC, initialized to weakly not taken (1), predict taken at 2/3, saturate between 0 and 3 and update on resolution. On a misprediction, discard all younger queue/station/buffer/result work, mark timing records flushed, redirect PC, and rebuild affected Qi from surviving producers. Do not blindly restore a checkpoint tag whose older producer has since completed. Older valid work keeps progressing; no wrong-path memory or cache effects are permitted. Reconstruct correct-path queue state on both outcomes without duplicating static instruction entries across loop iterations.

Confirm this interpretation with the TA before finalizing branch behavior. No TA approval is claimed. Record the agreed explanation in the report. The starter has no branch execution yet.

## Integration seams

| Producer | Consumer | Contract |
| --- | --- | --- |
| Member 4 parser | Both engines | `Program`, static instructions, labels and source lines |
| Member 2 registers | Members 1/3/4 | `read_operand(state, name) -> (value, tag)`, source capture before rename |
| Member 1 execution | Member 2 CDB | `CDBResult(tag, value, dynamic_id, completed_cycle)` |
| Member 2 CDB | Stations/buffers/registers | `arbitrate(requests, cycle)` then `broadcast(state, result)` |
| Member 3 memory | Both engines | `read_value`, `write_value`, `access -> CacheAccess`, `can_access` |
| Member 4 branches | Members 1/2 | `predict`, `update`, `resolve_branch`; coordinate retirement/tag recovery |
| Both engines | Member 6 GUI | Detached `SimulationState`, identical cycle/reset API |

These helper stubs intentionally raise `NotImplementedError` until their owners implement them. Extend signatures together if integration requires more information; do not create duplicate model classes.

## Regular pipeline (Member 5)

Implement IF/ID/EX/MEM/WB with in-order execution/completion, explicit stage occupancy, hazards, structural stalls, configured multicycle EX, and the same parser, arithmetic semantics, memory/cache and branch policy. Document forwarding and branch resolution choices. Final registers and memory must match Tomasulo for terminating examples under the same initial values; cycle counts can differ and should be explained. No universal speedup claim is required.
