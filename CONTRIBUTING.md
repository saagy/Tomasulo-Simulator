# Team workflow

1. Assign yourself one of the six task issues; do not take another member's owned task.
2. Clone/pull the base branch and create `member-N-short-description`.
3. Read `docs/architecture.md` and the references attached to your issue. Start against the shared models even while collaborators implement their modules.
4. Keep public interfaces compatible. Put implementation in your subsystem under `simulator/` and use absolute imports such as `from simulator.models import SimulationState`. Discuss changes to shared files with affected owners in the issue; update contracts and tests with any agreed change.
5. Implement your module and meaningful behavioral tests in `tests/test_<module>.py`. Member 5 coordinates integration tests, but does not own all testing work.
6. Run `python -m unittest discover -s tests -v` and both `--inspect` modes. For GUI changes, launch the app and verify interaction.
7. Open a PR referencing `Closes #N`, state test results and remaining limitations, and get another member to review it.
8. Add your report section and explain your code to the team before the evaluation.

Suggested integration order: shared contracts -> registers/parser/memory helpers -> Tomasulo and CDB -> cache/branch integration -> pipeline and GUI -> end-to-end comparisons. Each owner can begin independently using the interfaces and example programs.

The current tests verify starter contracts only. Passing them does not mean the simulator meets the project brief. Add trace-based and final-state tests as each subsystem lands.
