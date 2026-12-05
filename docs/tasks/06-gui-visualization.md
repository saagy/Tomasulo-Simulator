# Member 6: GUI controls and cycle-by-cycle visualization

One primary owner: assign yourself before starting. Estimated effort from the team plan: 6-9 hours. Include GUI verification, integration and a report section.

## Ownership and starting point

Own `simulator/gui/`; coordinate shared launcher changes in `main.py`. The Tkinter starter already opens, loads assembly, selects a mode, resets, renders initial state and calls the common engine API. Its panes are basic text previews and configuration is read-only; execution is pending engine implementation.

## Work

- Add validated pre-run inputs for every instruction latency, all station/buffer sizes, cache capacity/block size/hit latency/miss penalty and register initial values (plus a practical way to initialize memory for demos).
- Display both register files with values/Qi, station Busy/Op/Vj/Vk/Qj/Qk/A/timers, load/store buffers, cache, instruction queue and pipeline stages.
- Display cycle number and per-dynamic-instruction issue/execution/write-result history, distinguishing loop iterations and flushed work.
- Complete Next Cycle, Run, Stop and Reset, file upload errors, simulation completion/errors and mode switching.
- Consume detached engine snapshots; keep all execution/cache/branch logic in their owning modules. Keep Run responsive with Tkinter callbacks.

## Acceptance criteria

- [ ] Users can load an assembly text file, choose either mode, set all required configuration values and initial registers, and begin a fresh simulation.
- [ ] Invalid settings/parser errors are understandable and do not destroy the last valid state.
- [ ] Every required structure and timing field updates after a step, including zero values, dependency tags, cache changes and flushed instruction history.
- [ ] Run keeps the window responsive; Stop pauses, Reset restores configured initial state, and changing modes starts a fresh engine.
- [ ] Input edits are applied by rebuilding/resetting before a run, rather than silently mutating a live simulation.
- [ ] Full official-loop demos work in both modes after engine integration; verify controls, resizing/scrolling and end-of-program behavior manually.
- [ ] Add relevant UI/controller tests where practical and record actual GUI checks/screenshots and user instructions in the report.

## Dependencies and references

Start UI work now using the existing snapshots; no backend completion needed for tables/settings. Coordinate additional display fields with all owners and both-mode behavior with Members 1/5. References: official brief pp.1-2; supplied task distribution owner 6; `docs/architecture.md` for the API. Avoid duplicating models or engine logic in widgets.
