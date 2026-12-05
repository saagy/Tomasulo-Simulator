# Tomasulo Simulator

CSEN 702, Winter 2026. Python 3.10+ starter for a six-person team.

## Start

```powershell
python main.py
python main.py examples/requirements_loop.asm
python main.py examples/requirements_loop.asm --inspect
python main.py examples/requirements_loop.asm --mode pipeline --inspect
python -m unittest discover -s tests -v
```

No pip packages are required. The window uses standard-library Tkinter (included in the usual Windows Python installer; Linux may need `python3-tk`). Run commands from the repository root.

**This is base code, not a completed simulator.** File loading, a basic parser, validated configuration, shared models, both engine lifecycle interfaces, detached initial snapshots, a preview GUI and contract tests are implemented. Execution, hazards/CDB, cache accesses, branch recovery, the regular pipeline and final GUI inputs remain assigned to the team. Next Cycle/Run explains the pending implementation; it does not fabricate results. Parser register/type/range validation also remains to be completed.

## Repository structure

```text
Tomasulo-Simulator/
├── main.py
├── simulator/
│   ├── __init__.py
│   ├── models.py          # Shared data contracts
│   ├── config.py          # Shared configuration
│   ├── engine.py          # Engine lifecycle and factory
│   ├── tomasulo/          # Member 1
│   ├── registers/         # Member 2: registers, hazards, CDB
│   ├── memory/            # Member 3: memory, cache, load/store
│   ├── control/           # Member 4: parser, queue, branches
│   ├── pipeline/          # Member 5
│   └── gui/               # Member 6
├── tests/
├── examples/
├── docs/
└── report/
```

Use absolute package imports such as `from simulator.models import SimulationState`.
Launch through root `main.py`; subsystem modules are imported by the launcher and engines.

## Claim one task

Open [repository issues](https://github.com/Mohamedtamer1265/Tomasulo-Simulator/issues), choose one of the six member tasks, assign yourself, and create a branch such as `member-3-memory-cache`. If GitHub does not let you assign yourself, the repository owner can grant collaborator access and assign the issue. Keep one primary owner per task. Everyone contributes module tests, integration and the report.

| Member | Primary responsibility | Files |
| --- | --- | --- |
| [1 / #1](https://github.com/Mohamedtamer1265/Tomasulo-Simulator/issues/1) | Tomasulo core engine | `simulator/tomasulo/tomasulo.py`, `simulator/tomasulo/reservation_station.py` |
| [2 / #2](https://github.com/Mohamedtamer1265/Tomasulo-Simulator/issues/2) | Registers, hazards and CDB | `simulator/registers/registers.py`, `simulator/registers/hazards.py`, `simulator/registers/cdb.py` |
| [3 / #3](https://github.com/Mohamedtamer1265/Tomasulo-Simulator/issues/3) | Memory, cache and load/store | `simulator/memory/memory.py`, `simulator/memory/cache.py`, `simulator/memory/load_store.py` |
| [4 / #4](https://github.com/Mohamedtamer1265/Tomasulo-Simulator/issues/4) | Parser, branches and predictor | `simulator/control/parser.py`, `simulator/control/branch_predictor.py`, `simulator/control/instruction_queue.py` |
| [5 / #5](https://github.com/Mohamedtamer1265/Tomasulo-Simulator/issues/5) | Regular pipeline and integration tests | `simulator/pipeline/pipeline.py`, `tests/` |
| [6 / #6](https://github.com/Mohamedtamer1265/Tomasulo-Simulator/issues/6) | GUI and visualization | `simulator/gui/` |

Shared: `simulator/models.py`, `simulator/config.py`, `simulator/engine.py`, `main.py`. Coordinate interface changes in the relevant issue before merging. Full task descriptions are versioned in [docs/tasks](docs/tasks).

## References and implementation rules

Read [the architecture contract](docs/architecture.md), [requirements and lecture mapping](docs/references.md), and [contribution workflow](CONTRIBUTING.md) before implementation. The official project requirements take priority over lecture examples; the task distribution supplies the six-owner plan. Suggested policies are documented separately from requirements. Supplied PDFs/PPTX files remain in their original locations and are not redistributed in this repository.

The assembly examples reproduce the official sample and lecture programs. Initial register and byte-memory values are set through `SimulationConfig` until the GUI editor is implemented. Comments use `;` or `//`; `#` belongs to immediate operands. Labels are case sensitive. Memory operands use `offset(Rn)`.

## Delivery

The supplied brief specifies **10 December 2026, 11:59 PM** for submission and evaluations on **12-19 December 2026**. Submit `TeamXX.zip` with source, report and a text file containing each member's name, ID and tutorial. See [report/README.md](report/README.md). Replace `XX` and complete team details before packaging.
