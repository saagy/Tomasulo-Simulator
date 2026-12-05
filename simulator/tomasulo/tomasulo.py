"""Tomasulo cycle scheduling using the shared register, memory and control helpers."""
from simulator.config import BRANCH_OPS, INTEGER_OPS, LOAD_OPS, STORE_OPS
from simulator.control import branch_predictor, instruction_queue
from simulator.engine import BaseEngine
from simulator.memory import load_store
from simulator.models import (
    BranchState,
    CDBResult,
    Instruction,
    InstructionStatus,
    LoadBuffer,
    ReservationStation,
    SimulationMode,
    SimulationState,
    StoreBuffer,
)
from simulator.registers import cdb, hazards, registers
from simulator.tomasulo import reservation_station


def _can_execute(state: SimulationState, dynamic_id: int) -> bool:
    return state.pending_branch is None or dynamic_id <= state.pending_branch.dynamic_id


class TomasuloEngine(BaseEngine):
    mode = SimulationMode.TOMASULO

    def stepCycle(self) -> SimulationState:
        if self._state.halted:
            return self.snapshot()

        # Commit the cycle only after execution and issue succeed.
        state = self.snapshot()
        state.cycle += 1
        state.cdb = None
        state.events.clear()
        resources = (*state.stations, *state.load_buffers, *state.store_buffers)
        free_at_start = {resource.tag for resource in resources if not resource.busy}

        self._advance_stations(state)
        self._advance_memory(state)
        self._publish_result(state)
        self._resolve_branch(state)
        self._issue(state, free_at_start)

        state.halted = (
            not state.instruction_queue
            and state.pending_branch is None
            and not any(resource.busy for resource in
                        (*state.stations, *state.load_buffers, *state.store_buffers))
        )
        self._state = state
        return self.snapshot()

    def _advance_stations(self, state: SimulationState) -> None:
        for station in state.stations:
            if not station.busy or station.remaining == 0:
                continue
            if not _can_execute(state, station.dynamic_id):
                continue
            timing = state.instruction_status[station.dynamic_id - 1]
            if station.remaining is None:
                if not hazards.operands_ready(station):
                    state.events.append(f"{station.tag} waits for operands")
                    continue
                timing.execution_start = state.cycle
                station.remaining = self.config.latencies[station.op]
                state.events.append(f"{station.tag} started {station.op} ({station.dynamic_id})")
            station.remaining -= 1
            if station.remaining == 0:
                station.result = reservation_station.execute(station.op, station.vj, station.vk)
                timing.execution_complete = state.cycle
                state.events.append(f"{station.tag} completed {station.op} ({station.dynamic_id})")

    def _advance_memory(self, state: SimulationState) -> None:
        buffers = sorted(
            (buffer for buffer in (*state.load_buffers, *state.store_buffers)
             if buffer.busy and _can_execute(state, buffer.dynamic_id)),
            key=lambda buffer: buffer.dynamic_id,
        )
        if not buffers:
            return

        # A newly computed address or a port freed this cycle is usable next cycle.
        service = load_store.service_for(state)
        next_address = next((buffer for buffer in buffers if buffer.address is None), None)
        if service.busy:
            dynamic_id = service.active.dynamic_id
            active = next(buffer for buffer in buffers if buffer.dynamic_id == dynamic_id)
            service.tick(state)
            active.remaining = service.active.remaining
            if service.done:
                is_store = isinstance(active, StoreBuffer)
                result = service.complete(
                    state, self.config, active.value if is_store else None,
                    store_allowed=_can_execute(state, active.dynamic_id),
                )
                if result.completed:
                    timing = state.instruction_status[active.dynamic_id - 1]
                    timing.execution_complete = state.cycle
                    state.events.append(f"{active.tag} completed {active.op} ({active.dynamic_id})")
                    if is_store:
                        timing.write_result = state.cycle
                        load_store.release(active)
                    else:
                        active.result = result.value
        else:
            for buffer in buffers:
                is_store = isinstance(buffer, StoreBuffer)
                if buffer.address is None or (not is_store and buffer.result is not None):
                    continue
                if not load_store.is_ready(buffer):
                    state.events.append(f"{buffer.tag} waits for store data")
                    continue
                if not load_store.can_access(
                    state, buffer.dynamic_id, buffer.address, buffer.width, is_store=is_store,
                ):
                    state.events.append(f"{buffer.tag} waits for an older memory access")
                    continue
                service.start(state, self.config, buffer.dynamic_id, buffer.op, buffer.address)
                buffer.remaining = service.active.remaining
                state.events.append(f"{buffer.tag} started memory service at byte {buffer.address}")
                break

        if next_address is not None:
            self._advance_address(state, next_address)

    def _advance_address(self, state: SimulationState, buffer: LoadBuffer | StoreBuffer) -> None:
        if buffer.base_tag is not None:
            state.events.append(f"{buffer.tag} waits for its base register")
            return
        if buffer.remaining is None:
            state.instruction_status[buffer.dynamic_id - 1].execution_start = state.cycle
            buffer.remaining = self.config.latencies[buffer.op]
            state.events.append(f"{buffer.tag} started address calculation ({buffer.dynamic_id})")
        buffer.remaining -= 1
        if buffer.remaining == 0:
            load_store.compute_address(buffer)

    def _publish_result(self, state: SimulationState) -> None:
        producers = [station for station in state.stations if station.kind != "branch"]
        requests = []
        for producer in (*producers, *state.load_buffers):
            if not producer.busy or producer.result is None:
                continue
            if not _can_execute(state, producer.dynamic_id):
                continue
            timing = state.instruction_status[producer.dynamic_id - 1]
            requests.append(CDBResult(producer.tag, producer.result, producer.dynamic_id,
                                      timing.execution_complete))

        if requests and (winner := cdb.arbitrate(requests, state.cycle)) is not None:
            cdb.broadcast(state, winner)

    def _resolve_branch(self, state: SimulationState) -> None:
        branch = state.pending_branch
        if branch is None:
            return
        timing = state.instruction_status[branch.dynamic_id - 1]
        if timing.execution_complete is None or timing.execution_complete >= state.cycle:
            return
        station = next(s for s in state.stations if s.dynamic_id == branch.dynamic_id)
        taken = bool(station.result)
        actual_next = station.a if taken else branch.branch_pc + 1
        mispredicted = taken != branch.predicted_taken
        # Correctly predicted instructions may have consumed part of the current queue.
        fetch_pc = actual_next if mispredicted else state.pc
        instruction_queue.resolve_branch(state, branch, taken, actual_next)
        state.pending_branch = None
        self._redirect(state, fetch_pc)
        reservation_station.release(station)
        timing.write_result = state.cycle
        state.events.append(
            f"{station.tag} resolved branch {branch.dynamic_id} to PC {actual_next}"
        )

    def _redirect(self, state: SimulationState, pc: int) -> None:
        state.pc = pc
        state.instruction_queue = list(range(pc, len(self.program.instructions)))

    def _issue(self, state: SimulationState, free_at_start: set[str]) -> None:
        if not state.instruction_queue:
            return
        instruction = self.program.instructions[state.instruction_queue[0]]
        opcode = instruction.opcode
        pc = instruction.index
        if opcode in BRANCH_OPS and state.pending_branch is not None:
            state.events.append(f"Issue stalled at PC {pc} while a branch is unresolved")
            return

        if opcode in LOAD_OPS + STORE_OPS:
            is_load = opcode in LOAD_OPS
            pool = state.load_buffers if is_load else state.store_buffers
            resource = next((buffer for buffer in pool if buffer.tag in free_at_start), None)
            resource_name = "load buffer" if is_load else "store buffer"
        else:
            kind = reservation_station.station_kind(opcode)
            resource = reservation_station.find_free(
                (station for station in state.stations if station.tag in free_at_start), kind,
            )
            resource_name = f"{kind} station"
        if resource is None:
            state.events.append(f"Issue stalled at PC {pc} waiting for a free {resource_name}")
            return

        # Flushed rows stay in the history, so their IDs are never reused.
        dynamic_id = len(state.instruction_status) + 1
        if isinstance(resource, ReservationStation):
            predicted_pc = self._issue_station(state, instruction, resource, dynamic_id)
        else:
            self._issue_memory(state, instruction, resource, dynamic_id)
            predicted_pc = None
        state.instruction_status.append(InstructionStatus(dynamic_id, pc, issue=state.cycle))
        if predicted_pc is None:
            state.instruction_queue.pop(0)
            state.pc += 1
        else:
            self._redirect(state, predicted_pc)
        state.events.append(f"Issued {opcode} ({dynamic_id}) to {resource.tag} at PC {pc}")

    def _issue_station(self, state: SimulationState, instruction: Instruction,
                       station: ReservationStation, dynamic_id: int) -> int | None:
        opcode, operands = instruction.opcode, instruction.operands
        if opcode in BRANCH_OPS:
            left = registers.read_operand(state, operands[0])
            right = (0, None) if len(operands) == 2 else registers.read_operand(state, operands[1])
        else:
            left = registers.read_operand(state, operands[1])
            right = ((int(operands[2].removeprefix("#")), None) if opcode in INTEGER_OPS
                     else registers.read_operand(state, operands[2]))

        station.busy, station.op, station.dynamic_id = True, opcode, dynamic_id
        station.vj, station.qj = left
        station.vk, station.qk = right
        if hazards.operands_ready(station):
            station.ready_since = state.cycle

        if opcode not in BRANCH_OPS:
            registers.rename(state, operands[0], station.tag)
            return None

        station.a = self.program.labels[operands[-1]]
        predicted_taken = branch_predictor.predict(state.predictor, instruction.index)
        predicted_pc = station.a if predicted_taken else instruction.index + 1
        saved_tags = {register.name: register.qi for register in
                      (*state.integer_registers.values(), *state.floating_registers.values())}
        state.pending_branch = BranchState(dynamic_id, instruction.index, predicted_taken,
                                           predicted_pc, saved_tags)
        return predicted_pc

    def _issue_memory(self, state: SimulationState, instruction: Instruction,
                      buffer: LoadBuffer | StoreBuffer, dynamic_id: int) -> None:
        data, address = instruction.operands
        offset, base = address.removesuffix(")").split("(")
        base_value, base_tag = registers.read_operand(state, base.strip())
        if isinstance(buffer, LoadBuffer):
            load_store.fill_load_buffer(buffer, dynamic_id, instruction.opcode, int(offset),
                                        base_value, base_tag)
            registers.rename(state, data, buffer.tag)
        else:
            value, tag = registers.read_operand(state, data)
            load_store.fill_store_buffer(buffer, dynamic_id, instruction.opcode, int(offset),
                                         base_value, base_tag, value, tag)
