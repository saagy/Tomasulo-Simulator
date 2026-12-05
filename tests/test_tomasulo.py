"""Cycle traces for the Tomasulo engine and its subsystem interfaces."""
from pathlib import Path
from struct import pack, unpack_from
import unittest
from unittest.mock import patch

from simulator.config import SimulationConfig
from simulator.control import branch_predictor, instruction_queue
from simulator.control.parser import parse_file, parse_program
from simulator.engine import create_engine
from simulator.memory import load_store
from simulator.registers import registers
from simulator.tomasulo import reservation_station


EXAMPLES = Path(__file__).resolve().parents[1] / "examples"
HAS_REGISTERS = hasattr(registers, "capture_operands")
HAS_MEMORY = hasattr(load_store, "service_for")


def make_engine(source, **config):
    return create_engine("tomasulo", parse_program(source), SimulationConfig(**config))


def trace_to_halt(engine):
    states = [engine.snapshot()]
    for _ in range(500):
        if states[-1].halted:
            return states
        states.append(engine.step_cycle())
    raise AssertionError("Tomasulo did not halt within 500 cycles")


def timings(row):
    return row.issue, row.execution_start, row.execution_complete, row.write_result


def double_bytes(address, *values):
    return dict(enumerate(pack(f"<{len(values)}d", *values), start=address))


class ReservationStationTests(unittest.TestCase):
    def test_numeric_precision_and_signed_wraparound(self):
        cases = (
            ("ADDI", (1 << 63) - 1, 1, -(1 << 63)),
            ("SUBI", -(1 << 63), 1, (1 << 63) - 1),
            ("ADD.S", 16777217.0, -16777216.0, 0.0),
            ("SUB.S", 16777216.0, -1.0, 16777216.0),
            ("MUL.S", -3e38, 2.0, float("-inf")),
            ("DIV.S", 1.0, 3.0, 0.3333333432674408),
            ("ADD.D", 16777217.0, -16777216.0, 1.0),
            ("DIV.D", 1.0, 3.0, 1.0 / 3.0),
        )
        for opcode, left, right, expected in cases:
            with self.subTest(opcode=opcode):
                self.assertEqual(reservation_station.execute(opcode, left, right), expected)


@unittest.skipUnless(HAS_REGISTERS, "Requires the register and CDB helpers from issue #2")
class TomasuloExecutionTests(unittest.TestCase):
    def test_full_head_station_stalls_fifo_through_release_cycle(self):
        cfg = SimulationConfig(add_stations=1, initial_floating_values={"F2": 2.0, "F4": 4.0})
        cfg.latencies["ADD.D"] = 1
        engine = create_engine("tomasulo", parse_program("""
            ADD.D F0,F2,F4
            ADD.D F6,F0,F4
            ADDI R1,R0,#1
        """), cfg)
        states = trace_to_halt(engine)
        for cycle in (2, 3):
            self.assertEqual(states[cycle].instruction_queue, [1, 2])
            self.assertEqual(len(states[cycle].instruction_status), 1)
            self.assertIn(
                "Issue stalled at PC 1 waiting for a free add station", states[cycle].events,
            )
        self.assertEqual(states[3].cdb.tag, "A1")
        self.assertEqual(states[4].stations[0].vj, 6.0)
        self.assertEqual([row.issue for row in states[-1].instruction_status], [1, 4, 5])
        self.assertEqual(states[-1].floating_registers["F6"].value, 10.0)

    def test_independent_younger_instruction_executes_while_older_one_waits(self):
        cfg = SimulationConfig(initial_floating_values={"F2": 6.0, "F4": 2.0})
        cfg.latencies["MUL.D"] = 3
        engine = create_engine("tomasulo", parse_program("""
            MUL.D F0,F2,F4
            ADD.D F6,F0,F4
            SUB.D F8,F2,F4
        """), cfg)
        states = trace_to_halt(engine)
        self.assertIsNone(states[4].cdb)
        self.assertIsNone(states[5].instruction_status[1].execution_start)
        self.assertEqual(states[5].cdb.dynamic_id, 1)
        self.assertEqual([timings(row) for row in states[-1].instruction_status],
                         [(1, 2, 4, 5), (2, 6, 7, 8), (3, 4, 5, 6)])
        self.assertEqual(states[-1].floating_registers["F6"].value, 14.0)
        self.assertEqual(states[-1].floating_registers["F8"].value, 4.0)

    def test_same_cycle_completions_wait_and_publish_in_dynamic_order(self):
        cfg = SimulationConfig(initial_floating_values={"F2": 3.0, "F4": 2.0})
        cfg.latencies.update({"MUL.D": 2, "ADD.D": 1})
        engine = create_engine("tomasulo", parse_program("MUL.D F0,F2,F4\nADD.D F6,F2,F4"), cfg)
        states = trace_to_halt(engine)
        self.assertIsNone(states[3].cdb)
        self.assertEqual(states[4].cdb.dynamic_id, 1)
        self.assertEqual(states[4].stations[0].remaining, 0)
        self.assertEqual(states[4].stations[0].result, 5.0)
        self.assertFalse(states[4].halted)
        self.assertEqual(states[5].cdb.dynamic_id, 2)
        self.assertEqual([timings(row) for row in states[-1].instruction_status],
                         [(1, 2, 3, 4), (2, 3, 3, 5)])

    def test_self_dependent_sources_are_captured_before_rename(self):
        cfg = SimulationConfig(initial_integer_values={"R1": 10},
                               initial_floating_values={"F2": 5.0, "F6": 2.0})
        cfg.latencies["ADDI"] = 1
        engine = create_engine("tomasulo", parse_program("""
            ADDI R1,R1,#1
            ADD.D F2,F2,F6
            SUBI R1,R1,#-2
            ADD.D F2,F2,F6
            ADDI R0,R1,#7
        """), cfg)
        states = trace_to_halt(engine)
        integer = next(station for station in states[3].stations if station.dynamic_id == 3)
        floating = next(station for station in states[4].stations if station.dynamic_id == 4)
        self.assertEqual((integer.vj, integer.qj), (11, None))
        self.assertEqual((floating.vj, floating.qj), (None, "A1"))
        self.assertEqual(states[-1].integer_registers["R1"].value, 13)
        self.assertEqual(states[-1].integer_registers["R0"].value, 0)
        self.assertIsNone(states[-1].integer_registers["R0"].qi)
        self.assertEqual(states[-1].floating_registers["F2"].value, 9.0)

    def test_halt_reset_and_live_snapshots(self):
        engine = make_engine("SUBI R1,R1,#3", initial_integer_values={"R1": 8},
                             initial_memory={0: 255})
        initial = engine.snapshot()
        issued = engine.stepCycle()
        issued.stations.clear()
        issued.instruction_status[0].issue = 999
        issued.memory[0] = 0
        self.assertFalse(engine.snapshot().halted)
        self.assertIsNone(engine.snapshot().instruction_status[0].execution_start)
        final = trace_to_halt(engine)[-1]
        self.assertEqual(timings(final.instruction_status[0]), (1, 2, 3, 4))
        self.assertEqual(final.integer_registers["R1"].value, 5)
        self.assertEqual(final.memory[0], 255)
        self.assertEqual(engine.stepCycle(), final)
        self.assertEqual(engine.reset(), initial)
        self.assertEqual(trace_to_halt(engine)[-1], final)

    def test_divide_by_zero_leaves_the_last_successful_cycle(self):
        cfg = SimulationConfig(initial_floating_values={"F2": 1.0, "F4": -0.0})
        cfg.latencies["DIV.D"] = 1
        engine = create_engine("tomasulo", parse_program("DIV.D F0,F2,F4"), cfg)
        issued = engine.stepCycle()
        for _ in range(2):
            with self.assertRaisesRegex(ValueError, "Division by zero in DIV.D"):
                engine.stepCycle()
            self.assertEqual(engine.snapshot(), issued)


class BranchContractTests(unittest.TestCase):
    """Exercise Member 1 against the issue #4 prediction and resolution contract."""

    def setUp(self):
        predictor = patch.object(branch_predictor, "predict",
                                 side_effect=lambda counters, pc: counters.get(pc, 1) >= 2)
        resolver = patch.object(
            instruction_queue, "resolve_branch", side_effect=self.resolve_branch,
        )
        for replacement in (predictor, resolver):
            replacement.start()
            self.addCleanup(replacement.stop)

    @staticmethod
    def resolve_branch(state, branch, taken, next_pc):
        counter = state.predictor.get(branch.branch_pc, 1)
        state.predictor[branch.branch_pc] = min(3, counter + 1) if taken else max(0, counter - 1)
        if taken == branch.predicted_taken:
            return
        state.pc = next_pc
        for row in state.instruction_status:
            if row.dynamic_id > branch.dynamic_id:
                row.flushed = True
        for station in state.stations:
            if station.busy and station.dynamic_id > branch.dynamic_id:
                reservation_station.release(station)
        for buffer in (*state.load_buffers, *state.store_buffers):
            if buffer.busy and buffer.dynamic_id > branch.dynamic_id:
                load_store.release(buffer)
        registers.rebuild_tags(state, max_dynamic_id=branch.dynamic_id)


@unittest.skipUnless(HAS_REGISTERS, "Requires the register and CDB helpers from issue #2")
class TomasuloBranchTests(BranchContractTests):
    def test_branch_barrier_and_recovery_preserve_older_write(self):
        cfg = SimulationConfig(branch_stations=2)
        cfg.latencies["BEQ"] = 3
        engine = create_engine("tomasulo", parse_program("""
            ADDI R2,R0,#7
            BEQ R0,R0,TAKEN
            ADDI R2,R2,#99
            BEQZ R0,TAKEN
        TAKEN: SUBI R3,R2,#1
        """), cfg)
        states = trace_to_halt(engine)
        self.assertEqual(states[4].cdb.dynamic_id, 1)
        self.assertEqual(states[4].integer_registers["R2"].qi, "I2")
        self.assertIn("Issue stalled at PC 3 while a branch is unresolved", states[4].events)
        self.assertIsNotNone(states[5].pending_branch)
        self.assertIsNone(states[6].pending_branch)
        self.assertEqual(timings(states[6].instruction_status[1]), (2, 3, 5, 6))
        flushed = states[-1].instruction_status[2]
        self.assertTrue(flushed.flushed)
        self.assertEqual(timings(flushed), (3, None, None, None))
        issued = [row.instruction_index for row in states[-1].instruction_status]
        self.assertEqual(issued, [0, 1, 2, 4])
        self.assertEqual(states[-1].integer_registers["R2"].value, 7)
        self.assertEqual(states[-1].integer_registers["R3"].value, 6)

    def test_correct_prediction_preserves_fetch_progress(self):
        cfg = SimulationConfig(integer_stations=3, initial_integer_values={"R1": 1})
        cfg.latencies["BEQZ"] = 3
        engine = create_engine("tomasulo", parse_program("""
            BEQZ R1,END
            ADDI R2,R0,#2
            ADDI R3,R0,#3
            ADDI R4,R0,#4
        END:
        """), cfg)
        states = trace_to_halt(engine)
        self.assertEqual(states[5].instruction_queue, [])
        self.assertFalse(states[5].halted)
        rows = states[-1].instruction_status
        self.assertEqual([row.instruction_index for row in rows], [0, 1, 2, 3])
        self.assertEqual([row.execution_start for row in rows[1:]], [6, 6, 6])
        self.assertFalse(any(row.flushed for row in rows))


@unittest.skipUnless(HAS_REGISTERS and HAS_MEMORY, "Requires the helpers from issues #2 and #3")
class TomasuloMemoryAndExampleTests(BranchContractTests):
    def test_load_buffer_release_and_self_dependent_base(self):
        cfg = SimulationConfig(load_buffers=1, cache_miss_penalty=0,
                               initial_memory=dict(enumerate(pack("<2q", 8, 22))))
        cfg.latencies["LD"] = 1
        program = parse_program("LD R1,0(R1)\nLD R2,0(R1)\nADDI R3,R0,#1")
        engine = create_engine("tomasulo", program, cfg)
        states = trace_to_halt(engine)
        self.assertEqual(states[1].load_buffers[0].base_value, 0)
        self.assertIsNone(states[1].load_buffers[0].base_tag)
        self.assertEqual(timings(states[5].instruction_status[0]), (1, 2, 4, 5))
        self.assertEqual(states[5].instruction_queue, [1, 2])
        self.assertEqual(states[6].load_buffers[0].base_value, 8)
        self.assertEqual([row.issue for row in states[-1].instruction_status], [1, 6, 7])
        self.assertEqual(states[-1].integer_registers["R2"].value, 22)

    def test_only_the_overlapping_load_waits_for_a_store_with_pending_data(self):
        engine = make_engine("""
            MUL.D F4,F0,F2
            S.D F4,0(R0)
            L.D F6,8(R0)
            L.D F8,0(R0)
        """, cache_miss_penalty=0, initial_floating_values={"F0": 4.0, "F2": 2.0},
            initial_memory=double_bytes(0, 1.0, 3.0))
        states = trace_to_halt(engine)
        final = states[-1]
        mul, store, disjoint, overlapping = final.instruction_status
        self.assertLess(disjoint.write_result, mul.write_result)
        self.assertEqual(unpack_from("<d", states[store.write_result - 1].memory)[0], 1.0)
        self.assertLess(store.write_result, overlapping.execution_complete)
        self.assertEqual(final.floating_registers["F6"].value, 3.0)
        self.assertEqual(final.floating_registers["F8"].value, 8.0)

    def test_wrong_path_memory_never_calculates_an_address_or_touches_cache(self):
        engine = make_engine("BEQZ R0,END\nS.D F0,0(R0)\nL.D F2,16(R0)\nEND:",
                             initial_floating_values={"F0": 10.0})
        states = trace_to_halt(engine)
        self.assertEqual(len(states[-1].instruction_status), 3)
        self.assertFalse(any(block.valid for state in states for block in state.cache))
        self.assertEqual(states[-1].memory, states[0].memory)
        for row in states[-1].instruction_status[1:]:
            self.assertTrue(row.flushed)
            self.assertIsNone(row.execution_start)

    def test_lecture_11_12_example_with_serial_memory_timing(self):
        cfg = SimulationConfig(initial_integer_values={"R3": 4},
                               initial_floating_values={"F4": 2.0},
                               initial_memory=double_bytes(32, 8.0) | double_bytes(48, 2.0))
        engine = create_engine("tomasulo", parse_file(EXAMPLES / "lecture_11_12.asm"), cfg)
        final = trace_to_halt(engine)[-1]
        self.assertEqual([row.write_result for row in final.instruction_status],
                         [14, 24, 35, 27, 76, 30])
        for register, value in {"F0": 4.0, "F6": 8.0, "F8": 6.0, "F10": 0.5}.items():
            self.assertEqual(final.floating_registers[register].value, value)

    def test_lecture_13_loop(self):
        values = tuple(range(1, 11))
        cfg = SimulationConfig(initial_integer_values={"R1": 80},
                               initial_floating_values={"F2": 1.33},
                               initial_memory=double_bytes(8, *values))
        engine = create_engine("tomasulo", parse_file(EXAMPLES / "lecture_13_loop.asm"), cfg)
        final = trace_to_halt(engine)[-1]
        self.assertEqual(unpack_from("<10d", final.memory, 8), tuple(v * 1.33 for v in values))
        self.assertEqual(final.integer_registers["R1"].value, 0)
        loads = [row for row in final.instruction_status if row.instruction_index == 0]
        self.assertEqual(sum(not row.flushed for row in loads), 10)
        self.assertEqual([row.dynamic_id for row in final.instruction_status],
                         list(range(1, len(final.instruction_status) + 1)))

    def test_requirements_loop(self):
        cfg = SimulationConfig(initial_floating_values={"F4": 2.0, "F6": 1.0},
                               initial_memory=double_bytes(0, 1.0, 2.0, 3.0, 4.0))
        engine = create_engine("tomasulo", parse_file(EXAMPLES / "requirements_loop.asm"), cfg)
        final = trace_to_halt(engine)[-1]
        self.assertEqual(unpack_from("<4d", final.memory), (3.0, 5.0, 7.0, 9.0))
        self.assertEqual(final.integer_registers["R1"].value, 32)
        self.assertEqual(final.floating_registers["F2"].value, 9.0)


if __name__ == "__main__":
    unittest.main()
