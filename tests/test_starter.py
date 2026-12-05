"""Contract checks for integration; full behavioral tests belong to the owners."""
from pathlib import Path
import unittest
from simulator.config import SimulationConfig
from simulator.engine import create_engine
from simulator.models import Program
from simulator.control.parser import ParseError, parse_program, parse_file


class StarterContractTests(unittest.TestCase):
    def test_official_example_parses_labels_and_immediates(self):
        program = parse_file(Path(__file__).resolve().parents[1] / "examples/requirements_loop.asm")
        self.assertEqual(len(program.instructions), 8)
        self.assertEqual(program.labels["LOOP"], 2)
        self.assertEqual(program.instructions[0].operands[-1], "#0")
        self.assertEqual(program.instructions[-1].operands[-1], "LOOP")

    def test_parser_rejects_broken_programs_with_line_numbers(self):
        for source in ("LOOP: ADDI R1,R0,#1\nLOOP: SUBI R1,R1,#1",
                       "BNE R1,R2,MISSING", "L.D F0, invalid", "ADD.D F0,F1", "NOPE R1"):
            with self.subTest(source=source), self.assertRaisesRegex(ParseError, "Line"):
                parse_program(source)

    def test_both_engines_have_detached_snapshots_and_repeatable_reset(self):
        for mode in ("tomasulo", "pipeline"):
            cfg = SimulationConfig(initial_integer_values={"R1": 80}, initial_memory={8: 17})
            engine = create_engine(mode, parse_program("ADDI R1,R1,#1"), cfg)
            initial = engine.snapshot()
            initial.integer_registers["R1"].value = -1
            initial.memory[8] = 0
            cfg.initial_memory[8] = 255
            self.assertEqual(engine.snapshot().integer_registers["R1"].value, 80)
            self.assertEqual(engine.reset().memory[8], 17)
            self.assertTrue(all(not b.valid for b in engine.snapshot().cache))

    def test_configured_resources_are_used(self):
        cfg = SimulationConfig(add_stations=5, load_buffers=4, cache_size=256)
        state = create_engine("tomasulo", Program(), cfg).snapshot()
        self.assertEqual(sum(s.kind == "add" for s in state.stations), 5)
        self.assertEqual(len(state.load_buffers), 4)
        self.assertEqual(len(state.cache), 16)
        pipeline = create_engine("pipeline", Program(), cfg).snapshot()
        self.assertEqual(set(pipeline.pipeline_stages), {"IF", "ID", "EX", "MEM", "WB"})

    def test_invalid_configuration_is_rejected_before_engine_start(self):
        for changes in ({"block_size": 3}, {"cache_size": 17}, {"cache_hit_latency": 0},
                        {"load_buffers": 0}, {"initial_integer_values": {"R0": 1}},
                        {"initial_memory": {1024: 1}}, {"latencies": {}},
                        {"cache_miss_penalty": -1}):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                create_engine("tomasulo", Program(), SimulationConfig(**changes))

    def test_pipeline_stub_fails_without_fabricating_execution(self):
        engine = create_engine("pipeline", parse_program("ADDI R1,R0,#1"))
        before = engine.snapshot()
        with self.assertRaises(NotImplementedError):
            engine.stepCycle()
        self.assertEqual(engine.snapshot(), before)

    def test_empty_programs_halt_at_cycle_zero(self):
        for mode in ("tomasulo", "pipeline"):
            empty = create_engine(mode, Program())
            state = empty.stepCycle()
            self.assertTrue(state.halted)
            self.assertEqual(state.cycle, 0)


if __name__ == "__main__":
    unittest.main()
