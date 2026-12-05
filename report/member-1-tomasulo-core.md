# Member 1 — Tomasulo core engine

The engine issues at most one instruction per cycle from the FIFO head. A full station or buffer holds the entire queue. Allocation uses the resources that were free at the start of the cycle, so release in cycle N permits reuse in N+1. Issue reads source values or tags before renaming the destination, including when a source and destination are the same register.

Each arithmetic station advances independently. A ready instruction starts no earlier than the cycle after issue or its last operand wakeup. A latency of N counts the start cycle as the first execution cycle and completes on `start + N - 1`. The CDB selects the oldest dynamic instruction among results completed in earlier cycles. The losing results stay in their stations or load buffers. The broadcast wakes consumers, conditionally writes matching registers and releases the winning resource. An instruction issuing after a broadcast can capture its value in that same cycle.

Integer arithmetic wraps to signed 64 bits, and the register subsystem keeps `R0` fixed at zero. `.S` operands and results round to binary32, including overflow to signed infinity. `.D` uses binary64. Division by zero raises `ValueError`. An execution or issue error leaves the last successful cycle available for inspection. `events` contains the current cycle's activity and stalls. Status rows keep increasing dynamic IDs, including flushed rows, and reset returns to cycle zero with empty timing history.

## Memory and branch timing

The oldest unresolved effective address uses the opcode's configured latency. A completed address becomes eligible for the shared memory port the following cycle. Member 3's port charges one cache access and completes at `service start + cache latency`. Ordering uses the shared byte-range checks. A load retains its buffer through CDB publication. A store records both execution completion and write-result when its memory update completes. A port or buffer freed in that cycle can serve new work the following cycle.

The branch station captures integer operands and executes with the configured branch latency. The engine can issue along the predicted path with one unresolved branch. Younger instructions wait behind the branch through its resolution cycle, including effective-address calculation and cache service. A branch resolves on the cycle after execution completes and records its write-result cycle at resolution. The control helper owns predictor updates, wrong-path removal and tag recovery. On correct prediction the engine continues at the next unissued PC. On misprediction it rebuilds the queue from the actual next PC. The team branch policy awaits issue #4 integration and TA confirmation. [Shared architecture contract](../docs/architecture.md)

## Validation

The Python 3.12 suite passed 112 tests in an integration checkout using the register and CDB helpers from `3e3caf2` and the memory helpers from `accabdf`. The loop tests used a test double for the issue #4 prediction and recovery interface. Run `python -m unittest discover -s tests -v` after integrating those helper modules. Both CLI `--inspect` modes passed. [Register and CDB PR #7](https://github.com/Mohamedtamer1265/Tomasulo-Simulator/pull/7), [memory PR #8](https://github.com/Mohamedtamer1265/Tomasulo-Simulator/pull/8).

Default configuration applies unless listed under initial state. The lecture examples use the team's serial cache service and integer stations. Compare the resulting traces against the project timing contract when the lecture uses a different memory or integer timing model. [Source and lecture mapping](../docs/references.md)

| Program | Initial state | Halt cycle | Final state |
| --- | --- | ---: | --- |
| [Lectures 11–12](../examples/lecture_11_12.asm) | `R2=0`, `R3=4`, `F4=2.0`. Doubles `8.0` at byte 32 and `2.0` at byte 48. | 76 | `F0=4.0`, `F6=8.0`, `F8=6.0`, `F10=0.5` |
| [Lecture 13 loop](../examples/lecture_13_loop.asm) | `R1=80`, `F2=1.33`. Doubles `1` through `10` at bytes 8 through 80. | 123 | `R1=0` and all ten doubles scaled by `1.33` |
| [Official loop](../examples/requirements_loop.asm) | `F4=2.0`, `F6=1.0`. Doubles `[1, 2, 3, 4]` at bytes 0, 8, 16 and 24. | 59 | `R1=32`, `F2=9.0` and doubles `[3, 5, 7, 9]` |

The Lectures 11–12 trace shows the younger subtraction completing ahead of the older multiplication, with zero-based static PCs and one-based cycle numbers.

| PC and opcode | Issue | Execution start | Execution complete | Write result |
| --- | ---: | ---: | ---: | ---: |
| `0 L.D` | 1 | 2 | 13 | 14 |
| `1 L.D` | 2 | 4 | 23 | 24 |
| `2 MUL.D` | 3 | 25 | 34 | 35 |
| `3 SUB.D` | 4 | 25 | 26 | 27 |
| `4 DIV.D` | 5 | 36 | 75 | 76 |
| `5 ADD.D` | 6 | 28 | 29 | 30 |
