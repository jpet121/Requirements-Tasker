# Evidence-record commands

All --record, --file and --facts values are paths relative to the selected run.
Save UTF-8 JSON or Markdown files inside that run before invoking the controls.
Commands below use Windows `py -3`; use `python3` on Debian. Replace the IDs/paths
with actual saved records. These examples are formats, not real reviewer identities
or evidence. Do not create fictional execution records in a real run.

## Reviewer sequence

Save `review/practitioner-registration.json`:
```json
{
  "id": "practitioner",
  "session": "ACTUAL-SEPARATE-AGENT-ID",
  "author_session": "ACTUAL-DRAFT-AUTHOR-ID",
  "kind": "practitioner",
  "perspective": "AI-modeled relevant operator",
  "rationale": "Explain why this perspective matters for these requirements",
  "fresh_context_verified": true,
  "isolation_evidence": "review/execution.md",
  "context": ["REQUEST.md", "DECISIONS.md", "inputs/001-REQUIREMENTS.md"]
}
```

`review/execution.md` records actual tool/session identity, no-history creation,
allowed context, start time and limits. Set freshness false when unverified and
explain why. The control checks identity differences and files, not actual process
independence. The context paths accept only REQUEST.md, DECISIONS.md, sources.json
and files under inputs/. Include all relevant sources, not only the example file.

```text
py -3 scripts/tasker.py review --id <run-id> --action prepare --record review/practitioner-registration.json
```

Give the actual fresh reviewer only `review/contexts/practitioner/` and its manifest.
They save their independent first reading in that session. Copy/preserve it as a
run-relative report, then record it before releasing the draft:

```text
py -3 scripts/tasker.py review --id <run-id> --action observe --reviewer practitioner --file review/observations/practitioner.md
py -3 scripts/tasker.py review --id <run-id> --action release --reviewer practitioner
```

Only then send the original DRAFT.md and their saved trace copy under
review/releases/. Relevant lessons can now be supplied. Repeat with an actual
separate outside-analogy reviewer (kind outside), and specialists when useful.
Use a new reviewer ID/session when original REQUEST/copied inputs/source inventory
change governing requirements. Preserve the original source bytes, add an inventoried
owner amendment or start a new run, and give the new independent interpretation all
relevant sources. Preserve observations, release records and original draft.
Old-source-revision entries remain historical. Routine agent decision logs and
operating-method/code changes bind validation separately: closure becomes stale,
but original reviewers can actually recheck without a new session. Status returns
the current validation_signature for an explicit recheck record:

```json
{
  "session": "ACTUAL-ORIGINAL-REVIEWER-ID",
  "report": "review/actual-recheck-report.md",
  "disposition": "ready",
  "open_ids": [],
  "change_classification": {
    "kind": "engineering_or_operating_change",
    "reason": "What changed and why governing requirements are unchanged",
    "affected_ids": ["R-001"],
    "validation_signature": "COPY-CURRENT-VALUE-FROM-REVIEW-STATUS"
  }
}
```

This classification is required when decision/method validation changed since the
reviewer's last current closure (or registration before first closure). A real
material_owner_change is rejected on this route: preserve/update authoritative
source evidence and obtain new independent source interpretation. A declared
engineering classification does not prove owner intent; reviewers must check the
meaning. Operational owner permission such as a bounded debug extension can be
recorded without changing product scope. Changed final artifacts within the same
source revision require actual original-reviewer rechecks, not erased obligations.

After repair, give reviewers all four current final files: REQUIREMENTS.md,
TRACEABILITY.md, review/FINDINGS.md and
review/COVERAGE.md. Have them verify their material findings and check the actual
final artifact set. Save `review/practitioner-close.json`:

```json
{
  "session": "ACTUAL-SEPARATE-AGENT-ID",
  "report": "review/practitioner-closeout.md",
  "disposition": "ready",
  "open_ids": []
}
```

Use disposition blocked or provisional with affected IDs where appropriate.
Unverified freshness cannot close as ready. Review completion can still accurately
describe a reviewed provisional/blocked design; `ready_for_solution_selection` stays false.

```text
py -3 scripts/tasker.py review --id <run-id> --action close --reviewer practitioner --record review/practitioner-close.json
py -3 scripts/tasker.py review --id <run-id> --action status
```

Changing a final file/report invalidates current closure until affected reviewers
recheck it. Save each actual recheck report with a new path and close again;
closure history remains. A separate session name or JSON assertion is not proof
of execution. Keep actual user validation and owner approval separate.

## Debug record

```json
{
  "id": "DBG-001",
  "status": "investigating",
  "severity": "blocker",
  "affected_ids": ["R-003", "AC-003"],
  "expected": "The exact required outcome",
  "observed": "The actual mismatch",
  "cause": "Hypothesis, not yet confirmed",
  "cause_confirmed": false,
  "evidence": ["debug/reproduction.md"],
  "next_action": "Run the smallest distinguishing check"
}
```

```text
py -3 scripts/tasker.py debug --id <run-id> --action record --record debug/issue.json
py -3 scripts/tasker.py debug --id <run-id> --action status
```

An investigating update uses the same ID and a concrete continuation. For
new_evidence, the supporting files need genuinely new content hashes, not copied,
renamed, reordered or previously replayed bytes. For failed_check or
material_assumption, unchanged supporting evidence may remain if a new explicit
distinction record identifies the changed check/input or consequential assumption:
`{"kind":"failed_check","detail":"Actual changed check","distinction":["debug/changed-check.md"]}`.
File novelty does not prove meaningful evidence; record the actual observation. Three investigating rounds
are the default budget. An actual owner extension in run DECISIONS.md can be
referenced with --extend-decision <entry-id>; do not invent one or reset the same
problem under a new ID. Backlog is for advisory work, not unresolved blockers.

For status resolved, add nonempty correction, verification, valid_case and
failure_case fields and set cause_confirmed true. Evidence must contain the actual
checks, expected/observed outcomes and limits. A control validates record shape and
hashes; it cannot turn a declared result into an executed check. Resolution updates
preserve prior entries and do not require global lesson promotion.

## Lesson candidate, review and use

Save `debug/lesson.json` with sanitized reusable text:
```json
{
  "family": "selection-ambiguity",
  "trigger": "A boundary phrase leaves exact membership unclear",
  "action": "Confirm intended membership before expanding scope",
  "scope": {"task": "collection", "selection": "ambiguous-boundaries"},
  "exclude": [{"selection": "explicit-contiguous-range"}],
  "limits": "Explicitly requested contiguous ranges remain valid",
  "evidence": ["debug/reproduction.md", "debug/verification.md"],
  "author_session": "ACTUAL-AUTHOR-ID"
}
```

```text
py -3 scripts/tasker.py lessons --id <run-id> --action candidate --record debug/lesson.json
py -3 scripts/tasker.py lessons --action list
```

The candidate result includes its exact signature and possible-related IDs.
Exact identity uses Unicode NFC plus outer whitespace trim, preserving case, punctuation, operators and internal spacing. Exact duplicates merge evidence; wording/case changes are related-review hints rather than automatic merges. New evidence removes prior accepted
status until reviewed again. Family/token similarity is only a hint; the reviewer
must judge semantic duplication, conflicts and value. Signatures bind exact prose,
conditions and evidence; changing these requires a new review.

After a genuinely fresh registered reviewer receives the candidate *after* their
initial observation/draft release, save their independent report. Acceptance checks
the entire original context inventory, source/release/isolation/observation integrity;
later context changes disable reuse even if the run has since been archived. The
reviewer must differ from every author contributing new canonical evidence, not
only its original author. New contributors are preserved in the lesson signature.
An unrelated valid reviewer can accept; no final design closure is required merely
to review a lesson. A changed decision/method binding uses the same explicit
change_classification field shown above; a material owner change needs new source
interpretation. Acceptance record:

```json
{
  "reviewer": "outside",
  "signature": "COPY-EXACT-CURRENT-CANDIDATE-SIGNATURE",
  "report": "review/lesson-review.md",
  "sanitized": true,
  "related_dispositions": {},
  "conflicts": []
}
```

related_dispositions must account for every returned related ID with a substantive
reason. Distinguish conditional practices explicitly. conflicts entries, when
needed, contain id, reason and applicability_difference. Keep a duplicate's existing
canonical lesson and retire an unnecessary candidate rather than accept two copies.

```text
py -3 scripts/tasker.py lessons --id <run-id> --action accept --lesson LSN-001 --record review/lesson-accept.json
py -3 scripts/tasker.py lessons --id <run-id> --action match --facts facts.json
```

facts.json is a JSON object of inventoried text facts. Fact keys/values preserve symbols and case (C++, C#, C, Pa and pa remain distinct); only NFC and outer whitespace trim are automatic. Supply the actual declared keys/values, not inferred aliases. All applicability conditions
must match, exclusions must not, and evidence/acceptance hashes must remain current.
Candidates and stale entries do not become active recommendations. Matching does
not decide semantic conflicts or override requirements.

Local application record:
```json
{
  "decision": "exception",
  "affected_ids": "R-003, AC-003",
  "reason": "Explain this instance's requirements and the justified exception"
}
```

```text
py -3 scripts/tasker.py lessons --id <run-id> --action use --lesson LSN-001 --facts facts.json --record debug/lesson-use.json
```

Choose apply, exception or reject. A run-local entry does not mutate the shared
lesson. For retire, --record holds {"reason":"..."}; supersede additionally needs
"replacement":"LSN-002" naming a distinct current accepted entry. Both preserve
history. No lesson or debug command automatically edits requirements/instructions,
calls a provider API or implements the proposed solution.

## Review cycles and existing records
Explicitly reopening completed protocol work starts a new review cycle. Previous closure remains history. Original reviewers may actually recheck and close the current cycle, then an explicit evidence-bound checkpoint assertion restores current claims. Recorded review evidence and an asserted current claim are distinct. Old flags cannot silently become v2 approval on opt-in. First explicit quality preparation preserves the exact pre-opt-in state under review/quality-legacy-state.json and leaves old access.json intact.
Initial context paths must belong to the declared source inventory (or applicable run DECISIONS.md). An inputs/ prefix alone is insufficient. Preserve and inventory actual owner amendments; copying a draft or lesson into inputs/ does not make it original evidence.
