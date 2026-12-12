# Stage 1: draft from evidence

**Inputs:** exact `REQUEST.md`, relevant inventoried inputs, root/run decisions,
existing requirements and acceptance IDs, existing approval state when supplied.

**Actions:**

1. Identify intended users, task/decision supported, outcome, authoritative sources,
   scope and exclusions. Preserve the goal. If a data pull's purpose or field
   meaning is ambiguous, ask a focused question and continue independent work.
   Blank is unknown unless evidence defines it; a recorded zero is an observed
   zero. Do not silently coerce one to the other.
2. Select practical experts and intended-user perspectives specific to this
   request in `reviewers.json`. Explain inclusion and remit. Label AI-modeled roles
   as modeled, and support claims of established practice with documented evidence
   or supplied experience. A modeled perspective is not an interview or endorsement.
3. Save a complete `DRAFT.md`: one testable obligation per stable requirement ID,
   linked acceptance IDs. In `TRACEABILITY.md` give source location/rationale and
   status: explicit need, supported finding, assumption, proposal, exclusion, or
   open decision. Preserve valid supplied IDs and approval status.
4. Each criterion states starting condition, action/input, observable result, and
   evidence that would demonstrate success. Mark evidence as planned until
   actually obtained. Cover ordinary work, handoffs, material exceptions, boundaries.
   Keep proposals and unresolved decisions apart from required obligations.
5. Save relevant local decisions using the rule in `TASKER.md`. Do not promote
   them to root without owner direction.

**Outputs:** complete `DRAFT.md`, first-pass selections in `reviewers.json`,
`TRACEABILITY.md`, updated local decisions and `state.json` checkpoint.

**Completion check:** every known explicit need has a draft ID or a documented
open decision; every obligation has source/rationale and linked observable
criteria; no invented authority; unknowns preserved; complete first draft saved.
Use `checkpoint --stage review`, listing completed work, pending questions and
next action. Do not overwrite this draft during repair.

## Requirements-specific debug/learning

Before drafting, retrieve only current applicable advisory lessons from inventoried
project facts. Use them to improve clarification, trace checks and examples. Keep
requirements grounded in current source authority; memory is not a new obligation.
Do not expand into Step 3 solution selection. Record actual source/status and keep
unknowns unknown (including blank versus observed zero). Read docs/DEBUG-LEARNING.md
when an actual mismatch needs investigation. Save concrete defect evidence and
retain corrected IDs; promotion of a lesson is optional.
