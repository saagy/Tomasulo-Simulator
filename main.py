"""Run the starter GUI or inspect a program without opening a window."""
import argparse
from pathlib import Path
from simulator.config import SimulationConfig
from simulator.engine import create_engine
from simulator.models import Program, SimulationMode
from simulator.control.parser import ParseError, parse_file


def main() -> None:
    cli = argparse.ArgumentParser(description="CSEN 702 Tomasulo simulator starter")
    cli.add_argument("program", nargs="?", type=Path)
    cli.add_argument("--mode", choices=[m.value for m in SimulationMode], default="tomasulo")
    cli.add_argument("--inspect", action="store_true", help="validate parsing and print initial state")
    args = cli.parse_args()
    try:
        program = parse_file(args.program) if args.program else Program()
        if args.inspect:
            state = create_engine(args.mode, program, SimulationConfig()).snapshot()
            print(f"Mode: {state.mode.value}; cycle: {state.cycle}; instructions: {len(program.instructions)}")
            print(f"Labels: {program.labels}")
            print(f"Registers: {len(state.integer_registers)} integer, {len(state.floating_registers)} floating")
            print(f"Stations: {len(state.stations)}; load/store buffers: {len(state.load_buffers)}/{len(state.store_buffers)}")
            print(f"Cache: {len(state.cache)} invalid blocks; memory: {len(state.memory)} bytes")
            print("Starter only: cycle execution is assigned to the six team issues.")
        else:
            from simulator.gui.app import launch
            launch(program, SimulationMode(args.mode))
    except (OSError, ParseError, ValueError) as exc:
        cli.error(str(exc))


if __name__ == "__main__":
    main()
