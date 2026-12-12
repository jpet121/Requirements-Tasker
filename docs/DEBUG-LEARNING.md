# Debug observed problems; reuse only useful lessons

## Debug a run
Record the expected vs observed result, affected IDs, severity, evidence, hypotheses/confirmed cause, correction/check and next action. Use `debug --action record --record <run-relative.json>`; docs/RECORDS.md defines fields. A resolved record needs confirmed cause plus actual correction, verification, valid case and failure case. File hashes bind the evidence; the agent must actually execute/check what it claims. A prose prediction alone is not a tested correction.

Start with a reproducible distinguishing check where practical. Use the installed applicable diagnosis skill if available; record what ran. For semantic errors, use a concrete example that distinguishes the interpretations. Confirm the cause from evidence rather than turn a plausible guess into a rule. Measure a real performance concern before tuning; preserve the simple valid case when repairing a guard.

There are three investigating rounds per issue by default. A further round needs a concrete new-evidence/failed-check/material-assumption trigger. New evidence is compared by content hashes across the investigation history, not file names or ordering. Changed-check/material-assumption branches may retain unchanged support when a new distinction record identifies the actual change; copied proof alone never qualifies. After the budget, an actual owner extension decision recorded in run DECISIONS.md can authorize one extra round via --extend-decision. The operator must verify that entry is an owner instruction; a matching string alone does not prove authority. Resolved/backlog updates do not consume investigation rounds. A new ID is not a way to reset the same unresolved investigation. Blockers cannot be hidden in backlog. Stop repeating the same evidence; state the affected pending scope and continue independent work. Review does not require everyone to agree.
Each extension ID is consumed once for that issue; a later extra round needs a new actual owner extension. Identifying two differently worded issues as the same underlying problem remains a semantic review duty.

## Capture learning without creating another authority
A debug fix can finish with no reusable lesson. Promote only when the trigger/action would change a future decision or prevent a repeat. Raw run evidence stays local. Shared entries must be concise and sanitized: family, trigger, action, applicability facts, explicit exclusions, limits, evidence references and author session. No credentials, personal input contents, transcript extracts or private identifiers in shared lesson prose. The local registry still references managed run IDs/relative evidence paths; do not share a used registry as a clean public distribution.

Use lessons candidate. Exact NFC/outer-trim identities merge evidence into the existing canonical entry; symbols, case, operators and internal spacing stay significant; adding new evidence returns an accepted entry to candidate for review. Related family/text overlaps are review hints, not proof of semantic duplication. A changed trigger, scope, limits or remedy may justify a distinct lesson. The fresh reviewer supplies dispositions for every related hint: distinguish with reason, or use the existing lesson and retire the unnecessary candidate. No automatic semantic merge or contradictory-text resolution is claimed.

Only a fresh registered reviewer, after independent initial reading and draft release, can support acceptance. Its unchanged full context, sources, isolation/observation evidence and preserved draft release are checked. Acceptance binds context inventory through later active or archived reuse. Every contributor adding new canonical evidence is retained and excluded from accepting that revision; unchanged duplicate submissions stay no-ops. Supply their separate report, exact lesson signature, related-entry dispositions, explicit conflict/applicability differences and sanitized=true. These records require actual reviewer execution; a supplied session string cannot prove it. Candidate, accepted, superseded and retired history stays visible. Supersede names a distinct current accepted replacement; retire records the reason. Neither edits requirements or TASKER.md.
Acceptance binds the saved approval-record bytes and conflict/disposition metadata. Changed metadata disables reuse. Each changed lesson saves its previous revision; an unchanged exact-duplicate submission leaves the registry unchanged. Keep separate acceptance/report paths for distinct reviews so updating one does not stale another.

## Retrieve and handle exceptions
Inventory facts for this project and current stage as a run-relative JSON object with text values (for example {"form":"script","platform":"windows"}). `lessons match --facts facts.json` returns only accepted content-current lessons whose every applicability fact matches and whose exclusions do not match. Missing facts do not become assumed matches. Use meaningful facts, including relevant platform/tool version/workflow conditions. Conservative matching preserves symbols/case and cannot infer aliases, applicability or contradictory advice; the agent evaluates returned conflict records against current requirements.

Record an actual local apply/exception/reject with `lessons use`, affected IDs and reason. A justified local exception does not change the global lesson. If conflicts remain material, ask the owner only about consequential scope/meaning choices; preserve independent progress. Shared lessons stay advisory even after acceptance. Multiple conditional practices can both be valid. Do not load every lesson's evidence or all past runs on each task.

Evidence/acceptance-report changes invalidate reuse. Source/tool/context changes require checking applicability, recording the new facts and revalidating the affected lesson where necessary; there is no age-based automatic truth claim. Verified archives keep original evidence usable; permanent deletion can make a lesson stale and unavailable. Retirement/supersession preserves history. A hash confirms bytes, not truthful execution; semantic validation and context completeness remain operator/reviewer obligations.

## Review hygiene and distribution
Fresh reviewers first interpret sources without draft, debug theories, shared lessons or other reviewers' conclusions. Introduce relevant lessons only after observations are saved. This prevents shared memory from teaching every reviewer the same answer.

Keep build evidence separate from active work. A portable clean distribution uses reviewed program files plus an empty lesson registry, not your working registry, runs, archives, .control or verification exercise data. There is no automatic publication/telemetry/model training. Learned files preserve evidence across sessions; they do not retrain model weights.

## Earlier lesson records
Identity version 2 preserves meaningful symbols/case and contributor provenance.
Earlier entries/history remain readable but are not automatically usable or
accepted under new semantics. Some old normalization lost distinctions and some
merged author identities were never recorded; do not reconstruct or fabricate them.
Use actual original evidence to create a correctly scoped version-2 candidate,
obtain genuinely independent review and retire/supersede older guidance explicitly.
Main registry at this repair is empty; historical fixture registries remain frozen
with their original engine as past evidence, not current default recommendations.

## Authority in requirements work

Examples: a missing as-of obligation, unsupported low-stock threshold, conflated
zero/unknown, or acceptance criterion with no observable result can be debugged
against current sources. A lesson may prompt a question or coverage check. It
cannot add that example's field/threshold to an unrelated requirements set.
Preserve stable IDs, rationale/status and exclusions. Corrections that need a
new owner decision remain open; record what is known, not an invented agreement.

There is no software/app selection route in this tasker. New protocol readiness
is ready_for_solution_selection. Four final artifacts are REQUIREMENTS.md,
TRACEABILITY.md, review/FINDINGS.md and review/COVERAGE.md. Existing legacy ledgers
are retained, with no automatic v2 endorsement. The initial fresh reviewer context
excludes shared lessons; introduce them only after independent observations.
