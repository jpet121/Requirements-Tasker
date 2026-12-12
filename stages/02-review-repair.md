# Stage 2: fresh review and repair

**Inputs:** original request, relevant source copies, applicable owner decisions,
first-pass selections, saved draft and traceability (initially withheld).

**Actions:**

1. Select fresh practitioners/intended users and fresh outside experts who solved
   an analogous problem in another discipline. Record relevant analogy, specific
   challenge remit, modeled-role disclosure, and request-specific rationale in
   `reviewers.json`. A changed job title alone is not a useful outside perspective.
2. Prepare one clean initial context per reviewer under `review/contexts/`. Include
   only original request, relevant sources and applicable owner decisions. Exclude
   draft, drafting dialogue, other reviewers' findings, test answer keys and
   tasker verification results. Use separate agents with no inherited history
   where available. Instruct reviewers not to discover or read extra files.
3. Each reviewer must save their initial interpretation, expected outcomes,
   uncertainties and likely exceptions in `review/observations/<role>.md` before
   receiving the draft. Record observation path, hash, saved time, context manifest,
   and isolation evidence in `review/access.json`. Then explicitly release the
   draft and record release time. If isolation is unavailable, perform supported
   review but set `fresh_context_verified` false with the reason.
4. After release, check original inputs to draft for omissions and every draft
   obligation back to source for unsupported additions. Save `review/COVERAGE.md`.
   Walk an ordinary case and credible exception from input to usable output;
   identify actor, needed input and completion signal at every handoff.
5. Record each material finding in `review/FINDINGS.md`: finding ID, affected
   requirement/acceptance ID, evidence or concrete example, practical consequence,
   disposition and revised ID. Record disagreements affecting the result. A review
   may find no material defect; say so without inventing findings.
6. Repair supported defects directly in `REQUIREMENTS.md`, updating acceptance
   links and traceability while retaining valid IDs. Keep useful unsourced additions
   as separate proposals. Preserve `DRAFT.md`. Resolve factual issues from evidence;
   ask the owner about material scope/meaning/acceptance choices, with consequences
   and a supported recommendation. Continue independent work.

**Authoritative handoff format:** `REQUIREMENTS.md` begins with a short scope
statement and exclusions, then one clean numbered requirements list. Each entry
contains stable ID, one plain-language obligation, linked observable acceptance
criteria with starting condition, action/input, result and planned/actual evidence.
Link supporting source/status records by ID to `TRACEABILITY.md`. Keep reviewer
notes and history in supporting files. Put unresolved questions and proposals in
separate sections after the list. Do not turn an unresolved choice into a mandate.

**Outputs:** selections, independent observations, access records, coverage,
findings/dispositions, traceability, one authoritative `REQUIREMENTS.md`, checkpoint.

**Completion check:** every explicit need accounted for; every addition sourced or
proposed; linked criteria repaired; ordinary/exception walkthroughs saved; each
material finding disposed; freshness verified or explicitly unverified; remaining
owner questions visible. Record review completion with actual review evidence.
Record actual intended-user validation and explicit owner approval separately only
if obtained. A reviewed draft can be ready for owner decisions without approval.
Use `checkpoint --stage complete --output REQUIREMENTS.md --review-complete
--evidence <review-record-location>`, preserving pending issues and next action.

## Mechanical quality records and legacy continuity

For new protocol runs follow docs/RECORDS.md: prepare source-only contexts, save
observations, release preserved DRAFT.md/trace, independently report, repair the
four final files and obtain actual original-reviewer closure. Use
review/quality-access.json; leave older access.json/history untouched. New complete
claims require current practitioner/outside closure. Unavailable freshness keeps
ready_for_solution_selection false with truthful provisional review status.

Classify routine decision/method changes and actually recheck affected obligations
without forcing new sessions for an agent continuity note. Material owner scope
changes need preserved authoritative amendments and new independent interpretation.
Give reviewers applicable lessons only after source-first observations. A global
lesson must be independently reviewed by someone other than every evidence
contributor. Check requirement omissions, unsupported obligations, contradictions
and observable acceptance using concrete normal/exception cases; keep design,
implementation and future product verification outside this step.

Historical runs can resume read-only without ledger migration or new claims.
Explicit new quality preparation opts only the selected run into new mechanical
evidence; never fabricate provenance for its old review. New completion remains
canonical REQUIREMENTS.md, with user validation/owner approval separately evidenced.
