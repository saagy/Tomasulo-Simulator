# Member 4: Parser, instruction queue, branches and prediction

One primary owner: assign yourself before starting. Estimated effort from the team plan: 6-9 hours. Include module tests, integration and a report section.

## Ownership and starting point

Own `simulator/control/parser.py`, `simulator/control/instruction_queue.py` and `simulator/control/branch_predictor.py`. The starter parser already handles basic opcode/arity checks, labels, immediates, comments and `offset(Rn)` syntax. Complete semantic validation and control flow; do not replace shared Instruction/Program models.

## Work

- Validate register names/ranges/files, operand types, integer immediates, offsets, labels and useful line-specific errors. Preserve `#` immediate syntax.
- Implement PC/fetch/queue control, integer BEQ/BNE/BEQZ/BNEZ and loops; use unique dynamic IDs when an instruction repeats.
- Implement a per-PC 2-bit saturating predictor, initialized to 1 (weakly not taken), and update on actual resolution.
- Implement predicted-path issue with younger execution/architectural/cache effects blocked until branch resolution, as the proposed non-speculative policy.
- Flush younger issued/queued work on misprediction, mark timing records flushed, redirect PC, and reconstruct valid Qi without discarding older completed values.
- Coordinate the exact policy with Members 1/2/3/5 and confirm the brief's no-speculation/flush interpretation with the TA; document the agreed interpretation.

## Acceptance criteria

- [ ] Every supplied example parses; invalid opcode/register/type/immediate/address/label reports a useful source line.
- [ ] Taken, not-taken, backward loops and zero/nonzero integer branches work with pending source operands.
- [ ] Predictor transitions saturate at 0/3 and predictions use states 2/3 as taken.
- [ ] Wrongly issued instructions are actually removed, not merely hidden; wrong-path stores and cache accesses never execute.
- [ ] Correct-path and mispredicted-path recovery preserve surviving producers, register values/tags and dynamic timing history.
- [ ] One unresolved branch at a time is enforced; a second branch cannot escape the first branch barrier.
- [ ] Add tests for parser validation, all predictor transitions, taken/not-taken resolution, loop termination and misprediction with younger destination overwrite/store.
- [ ] Explain the policy and TA-confirmed interpretation in the architecture document/report, including any remaining uncertainty.

## Dependencies and references

Parser/predictor tests can begin immediately. Branch integration needs Members 1/2/3 and must be shared with Member 5. References: official brief pp.1-2; Lecture 13 slides 3-24. The brief also references Lectures 1-3 for syntax; these were not supplied, so check their formats before final parser sign-off. Read `docs/architecture.md` before implementing recovery.
